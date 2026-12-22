"""从本地规范记录计算行动队列，生成带只读公司详情链接的静态看板。"""
import html
import json
import re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def date_value(value):
    return value.get('start') if isinstance(value, dict) else value


def recommended_date(event, opening):
    key = {'assessment':'assessment', 'assessment_deadline':'assessment', 'interview':'interview'}.get(event.get('type'))
    invitation = (opening or {}).get(key) or {}
    if key and event.get('id') and invitation.get('milestone_id') == event['id'] and invitation.get('received_at'):
        return date_value(invitation.get('recommended_complete_by_estimate'))
    return None


def date_state(value, now, rules):
    if not value:
        return 'verify'
    try:
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            days = (date.fromisoformat(value) - now.date()).days
            overdue, soon = days < 0, 0 <= days <= rules['urgent_days']
        else:
            due = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if due.tzinfo is None:
                return 'verify'
            delta = due - now
            overdue = delta.total_seconds() < 0
            soon = 0 <= (due.astimezone(now.tzinfo).date() - now.date()).days <= rules['urgent_days']
    except (ValueError, TypeError):
        return 'verify'
    if overdue:
        return 'overdue'
    return 'urgent' if soon else 'upcoming'


def action_scope(event, opening=None):
    if event.get('action_scope'):
        return event['action_scope']
    # A saved company lead is not a personal task; company invitations need explicit scope.
    if opening and opening.get('record_kind') != 'business_line_lead' and opening['properties'].get('Status') not in ('关注', None):
        return 'tracked'
    return 'opportunity'


def event_state(event, now, rules, opening=None):
    """Escalate evidenced action dates without turning recommendations into expiry."""
    if event.get('state') in ('done', 'completed', 'cancelled') or event.get('applicability') == 'not_applicable':
        return 'inactive'
    if opening:
        props = opening['properties']
        if props.get('Status') in rules['inactive_statuses'] or props.get('JD Fit Override') == 'Exclude' or opening.get('eligibility') == 'failed':
            return 'inactive'
        if event.get('type') == 'application_deadline' and props.get('Status') in rules['submitted_statuses']:
            return 'inactive'
    if action_scope(event, opening) == 'opportunity':
        return 'opportunity'
    hard = date_state(date_value(event.get('due_at')), now, rules)
    recommended = date_state(recommended_date(event, opening), now, rules)
    if hard == recommended == 'verify':
        return 'verify'
    if hard == 'overdue':
        return 'overdue'
    if hard == 'urgent' or recommended in ('urgent', 'overdue'):
        return 'urgent'
    return 'upcoming'


def event_sort_key(event):
    times = []
    for value in (date_value(event.get('due_at')), event.get('recommended_at')):
        try:
            when = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if when.tzinfo is None:
                when = when.replace(tzinfo=ZoneInfo('Asia/Shanghai'))
            times.append(when.timestamp())
        except (ValueError, AttributeError):
            pass
    return min(times, default=float('inf'))


def build_view(root=ROOT, now=None):
    rules = read_json(root / 'priority_rules.json')
    now = now or datetime.now(ZoneInfo(rules['timezone']))
    if now.tzinfo is None:
        raise ValueError('计算时间必须包含时区')
    now = now.astimezone(ZoneInfo(rules['timezone']))
    companies = read_json(root / 'companies.json')['records']
    openings = read_json(root / 'openings.json')['records']
    by_company = {cid: [] for cid in companies}
    for oid, op in openings.items():
        for cid in op['properties'].get('Company', []):
            if cid not in companies:
                raise ValueError(f'岗位 {oid} 的公司关系不存在：{cid}')
            by_company[cid].append((oid, op))
    aliases = {}
    for cid, c in companies.items():
        target = c.get('display_with_company_id')
        if target:
            if target not in companies or target == cid or companies[target].get('display_with_company_id'):
                raise ValueError(f'无效显示别名：{cid}')
            aliases.setdefault(target, []).append(cid)

    result, all_events, reminders = [], [], []
    for cid, c in companies.items():
        if c.get('display_with_company_id'):
            continue
        group_ids = [cid, *aliases.get(cid, [])]
        related = list({oid: op for gid in group_ids for oid, op in by_company[gid]}.items())
        pr = c.get('priority', {})
        base = c['properties'].get('Execution Batch') or '待判断'
        if base not in rules['batches']:
            raise ValueError(f'未知基础批次：{base}')
        name = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', c['properties']['Company'])
        entries = []
        for gid in group_ids:
            for raw in companies[gid].get('milestones', []):
                linked = openings.get(raw.get('opening_id'))
                if raw.get('opening_id') and linked is None:
                    raise ValueError(f'节点关联的岗位不存在：{raw["opening_id"]}')
                if linked and not set(linked['properties'].get('Company', [])) & set(group_ids):
                    raise ValueError(f'节点关联了其他公司的岗位：{raw["opening_id"]}')
                # 单个岗位所属的截止期限只在岗位中维护。
                entries.append((raw, linked))
            for raw in companies[gid].get('reminders', []):
                if raw.get('state', 'open') == 'open':
                    if date_value(raw.get('due_at')):
                        entries.append(({**raw, 'type':'reminder', 'title':raw.get('text') or '公司提醒', 'action':raw.get('text')}, openings.get(raw.get('opening_id'))))
                    else:
                        linked = openings.get(raw.get('opening_id'))
                        if event_state(raw, now, rules, linked) == 'inactive':
                            continue
                        reminders.append({'company': name, 'company_id': cid, **raw, 'action_scope': action_scope(raw, linked)})
        for oid, op in related:
            props = op['properties']
            if props.get('Status') in rules['inactive_statuses'] or props.get('JD Fit Override') == 'Exclude' or op.get('eligibility') == 'failed':
                continue
            deadline = date_value(props.get('Deadline'))
            if deadline:
                entries.append(({'id': f'{oid}-application', 'opening_id': oid, 'title': f'{props["Opening"]} · 网申截止', 'type': 'application_deadline', 'due_at': deadline, 'source': op.get('deadline_source'), 'applicability': op.get('deadline_applicability', 'unknown')}, op))
            entries.extend(({**event, 'opening_id': oid}, op) for event in op.get('milestones', []))
            for rem in op.get('reminders', []):
                if rem.get('state', 'open') == 'open':
                    if date_value(rem.get('due_at')):
                        entries.append(({**rem, 'opening_id':oid, 'type':'reminder', 'title':rem.get('text') or '岗位提醒', 'action':rem.get('text')}, op))
                    else:
                        reminders.append({'company': name, 'company_id': cid, **rem, 'opening_id':oid, 'action_scope':action_scope(rem, op)})
            duplicate_follow_up = any(date_value(e.get('due_at')) == date_value(op.get('follow_up_date')) and (e.get('action') or e.get('text')) == op.get('next_action') for e in op.get('milestones', []) + op.get('reminders', []))
            if op.get('follow_up_date') and not duplicate_follow_up:
                entries.append(({'id':f'{oid}-follow-up', 'opening_id':oid, 'type':'follow_up', 'title':props.get('Opening', '岗位') + ' · 跟进', 'action':op.get('next_action') or '核实岗位后续进展', 'due_at':date_value(op['follow_up_date']), 'source':'本地岗位 follow_up_date', 'applicability':'confirmed'}, op))
        company_events = []
        seen = set()
        for event, op in entries:
            identity = (event.get('opening_id'), event.get('id'), date_value(event.get('due_at')))
            if event.get('id') and identity in seen:
                continue
            seen.add(identity)
            state = event_state(event, now, rules, op)
            if state == 'inactive':
                continue
            item = {**event, 'company':name, 'company_id':cid, 'state':state, 'action_scope':action_scope(event, op)}
            item['needs_verification'] = event.get('applicability') != 'confirmed' or not event.get('source')
            invitation_key = {'assessment_deadline':'assessment', 'assessment':'assessment', 'interview':'interview'}.get(event.get('type'))
            invitation = (op or {}).get(invitation_key) or {}
            invitation_url = (invitation.get('entry') or invitation.get('meeting_url') or invitation.get('url')) if invitation.get('milestone_id') == event.get('id') else None
            item['entry'] = event.get('url') or invitation_url or (op or {}).get('properties', {}).get('Application') or c['properties'].get('Careers')
            item['recommended_at'] = recommended_date(event, op)
            item['recommendation_elapsed'] = date_state(item['recommended_at'], now, rules) == 'overdue'
            company_events.append(item)
            all_events.append(item)
        urgent = sorted((e for e in company_events if e['state'] in ('urgent','overdue')), key=event_sort_key)
        active = [(oid,op) for oid,op in related if op['properties'].get('Status') not in rules['inactive_statuses'] and op['properties'].get('JD Fit Override') != 'Exclude' and op.get('eligibility') != 'failed']
        # 公司级旧业务线资料不能盖过已经在推进的具体申请。
        concrete = [(oid, op) for oid, op in active if op.get('record_kind') != 'business_line_lead']
        ordered = sorted(concrete or active, key=lambda item: item[1]['properties'].get('Status') not in rules['submitted_statuses'])
        pending = list(dict.fromkeys(op['next_action'] for _,op in ordered if op.get('next_action')))
        check = pr.get('current_check', '')
        if urgent:
            step = event_label(urgent[0]) + ' · ' + urgent[0]['title'] + '：' + event_action(urgent[0])
        elif pending:
            step = pending[0]
        elif active and all(op['properties'].get('Status') in rules['submitted_statuses'] for _,op in active):
            step = '已进入申请流程；按实际通知补充下一步或跟进日期。'
        elif related and not active:
            step = '已有申请已结束；其他招聘机会保留在资料中，未选择前不催办。'
        elif c.get('referral_contact', {}).get('next_action'):
            step = c['referral_contact']['next_action']
        elif base == '待判断':
            step = '先明确希望投的业务方向，再判断投入批次与简历适配。'
        elif base == 'P1':
            step = '按当前地域策略核实应届/实习 JD、申请成本及接受意愿，再决定投递。'
        elif base == 'P3':
            step = '按当前地域策略核实招聘窗口与岗位；补查团队工时、福利和语言要求。'
        elif base == 'P4':
            step = '出现符合当前地域策略的合适岗位且申请成本低时再跟进。'
        else:
            step = '按当前地域策略查看本届岗位与笔试/截止安排，筛出合适方向。'
        shelved = bool(pr.get('shelved')) and not active and not any(e['state'] != 'opportunity' for e in company_events)
        if shelved:
            step = c.get('next_action') or '本轮暂不跟进；保留历史资料。'
        candidate = not shelved and (not related or any(op['properties'].get('Status') not in rules['submitted_statuses'] for _,op in (concrete or active)))
        result.append({'id':cid, 'name':name, 'batch':base, 'effective':'P0' if urgent else base, 'step':step, 'reason':pr.get('reason','待补充分组依据'), 'basis':pr.get('basis',''), 'intent':pr.get('intent','待判断'), 'check':check, 'order':pr.get('order',100), 'pilot_candidate':pr.get('pilot_candidate',False), 'queue_candidate':candidate, 'events':company_events, 'aliases':[companies[i]['properties']['Company'] for i in group_ids[1:]], 'active_opening_count':len(active), 'opening_states':list(dict.fromkeys(op['properties'].get('Status','未知') for _,op in (concrete or active or related))), 'evidence':pr.get('evidence',[])})
        result[-1]['shelved'] = shelved
        result[-1]['careers'] = list(dict.fromkeys(companies[i]['properties']['Careers'] for i in group_ids if companies[i]['properties'].get('Careers')))
    rank = {b:i for i,b in enumerate(['P0','P1','P2','P3','P4','待判断'])}
    result.sort(key=lambda x:(rank[x['effective']], min((event_sort_key(e) for e in x['events'] if e['state'] in ('urgent','overdue')), default=float('inf')), x['order'], x['name'].casefold()))
    urgent = sorted((e for e in all_events if e['state']=='urgent'), key=event_sort_key)
    overdue = sorted((e for e in all_events if e['state']=='overdue'), key=event_sort_key)
    verify = sorted((e for e in all_events if e['state']=='verify'), key=event_sort_key)
    counts = {b:sum(c['batch']==b for c in result) for b in rules['batches']}
    warnings = []
    if counts['P1'] > rules['pilot_capacity']:
        warnings.append(f'试水池超过 {rules["pilot_capacity"]} 家，请在 Codex 中复核范围。')
    # 版本就绪读取现有索引；不在看板维护另一份简历状态。
    index = root.parent / '02_简历版本' / '00_版本索引.md'
    readiness = []
    if index.exists():
        for line in index.read_text(encoding='utf-8').splitlines():
            fields = [x.strip() for x in line.strip('|').split('|')]
            if fields and fields[0].startswith(('R1 ', 'R2 ', 'R3 ')) and len(fields)>1:
                readiness.append({'version':fields[0], 'status':fields[1]})
    return {'generated_at':now.isoformat(timespec='seconds'), 'rules':rules, 'companies':result, 'counts':counts, 'record_count':len(companies), 'urgent':urgent, 'overdue':overdue, 'verify':verify, 'reminders':reminders, 'warnings':warnings, 'readiness':readiness}


def esc(text):
    return html.escape(str(text or ''), quote=True)


def company_link(identifier, name):
    return f'<a class="company-link" href="公司详情.html#company-{esc(identifier)}">{esc(name)}</a>'


def pretty_date(value):
    if not value:
        return '日期待确认'
    value = str(value)
    if len(value)==10:
        return f'{int(value[5:7])} 月 {int(value[8:10])} 日'
    try:
        when = datetime.fromisoformat(value.replace('Z','+00:00')).astimezone(ZoneInfo('Asia/Shanghai'))
        return f'{when.month} 月 {when.day} 日 {when:%H:%M}'
    except ValueError:
        return value


def event_label(event):
    if event['state'] == 'overdue':
        return 'P0·逾期待处理'
    if event['state'] == 'urgent':
        return 'P0·待核实' if event.get('needs_verification') else 'P0·待办理'
    return '待核实' if event.get('needs_verification') else '后续安排'


def event_action(event):
    if event.get('action'):
        return event['action']
    if event['state'] == 'overdue':
        return '核实实际进度、延期或补救入口；确认已完成或不再跟进后结束提醒。'
    if event.get('needs_verification'):
        return '优先核实日期、具体岗位及资格；符合条件后再决定办理。'
    return event.get('action') or '按安排处理该事项'


def event_time_text(event):
    parts = []
    if event.get('recommended_at'):
        parts.append('建议完成时间（估算）：' + pretty_date(event['recommended_at']))
        if event.get('recommendation_elapsed'):
            subject = '面试' if event.get('type') == 'interview' else '测评'
            parts.append(f'已过建议时间，待处理（不代表{subject}已失效）')
    due = date_value(event.get('due_at'))
    if due:
        label = '硬截止：' if event.get('type', '').endswith('_deadline') or event.get('type') == 'assessment' else '安排时间：'
        if event.get('type') in ('reminder', 'follow_up'):
            label = '提醒／跟进日期：'
        if event.get('needs_verification'):
            label = '记录日期（日期、来源或适用范围待核）：'
        parts.append(label + pretty_date(due))
    elif event.get('recommended_at'):
        parts.append('硬截止：未确认')
    return '；'.join(parts) or '日期待确认'


STYLE = '''
:root{color-scheme:light;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;color:#182434;background:#eef2f6;font-size:16px}*{box-sizing:border-box}body{margin:0;line-height:1.6}main{max-width:1440px;margin:auto;padding:36px 40px 72px}header{display:flex;justify-content:space-between;gap:24px;border-top:5px solid #193c66;padding-top:20px;margin-bottom:28px}h1{font-size:30px;letter-spacing:.04em;margin:0 0 7px}h2{font-size:21px;margin:0 0 14px}h3{font-size:17px;margin:0 0 5px}p{margin:5px 0 12px}.muted{color:#526275}.stamp{font-size:14px;text-align:right;max-width:400px}.eyebrow{font-size:14px;font-weight:650;color:#21466f;margin-bottom:4px}.layout{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(300px,1fr);gap:22px;align-items:start}.panel{background:#fff;border:1px solid #d3dce7;border-radius:8px;padding:24px;margin-bottom:22px}.notice{border-left:4px solid #b26d0e;background:#fff8e9;padding:14px 16px;margin:0 0 16px}.empty{padding:14px 16px;background:#f3f6fa;border:1px solid #dce3ed;color:#41536a}.task{padding:15px 0;border-top:1px solid #e0e6ef}.task:first-of-type{border-top:0;padding-top:0}.task:last-child{padding-bottom:0}.task-meta{font-size:14px;color:#58667a}.badge{display:inline-block;font-size:14px;font-weight:650;padding:2px 8px;border-radius:4px;margin-right:8px;background:#e4edf8;color:#203f67}.P0{background:#fae4e2;color:#9d2727}.P1{background:#e3f1ed;color:#185848}.P2{background:#e4edf8;color:#234d83}.P3{background:#eee8f6;color:#5e3a80}.P4{background:#ebedf0;color:#535f6b}.rule-line{font-size:14px;color:#56657a;margin-bottom:20px}.batch{margin-top:30px}.batch-title{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}.batch-title span{font-size:15px;font-weight:400;color:#526275}.rows{background:#fff;border:1px solid #d3dce7;border-radius:8px;overflow:hidden}.company{display:grid;grid-template-columns:minmax(190px,1fr) minmax(260px,2.4fr);gap:24px;padding:20px 24px;border-bottom:1px solid #dfe5ed}.company:last-child{border-bottom:0}.company-name{font-weight:650;font-size:17px;overflow-wrap:anywhere}.company p{margin:0 0 6px}.small{font-size:14px;color:#56657a}.colhead{background:#193c66;color:#fff;font-size:14px;font-weight:600;padding-top:10px;padding-bottom:10px}.source{font-size:13px;overflow-wrap:anywhere;color:#657387;margin-top:5px}.source-inventory{font-size:14px;overflow-wrap:anywhere}footer{border-top:1px solid #cbd5e2;margin-top:30px;padding-top:20px;font-size:14px;color:#526275}ul{padding-left:20px;margin:8px 0}li{margin:7px 0} @media(max-width:850px){main{padding:22px 18px 48px}header{display:block}.stamp{text-align:left;max-width:none;margin-top:14px}.layout{grid-template-columns:1fr;gap:0}.panel{padding:19px}.company{grid-template-columns:1fr;gap:10px;padding:18px}.colhead{display:none}h1{font-size:26px}}@media print{body{background:#fff}main{max-width:none;padding:0}.panel,.rows{border-radius:0}.company,.task{break-inside:avoid}.layout{display:block}.stamp{text-align:left}header{display:block}.panel{padding:12px}footer{font-size:12px}}
'''
STYLE += '''
.company-link{color:inherit;text-decoration:underline;text-decoration-color:#b2c3d6;text-underline-offset:4px}.company-link:hover{color:#205886;text-decoration-color:currentColor}.company-link:focus-visible{outline:3px solid #c88721;outline-offset:4px}
'''


def render(view):
    stamp = datetime.fromisoformat(view['generated_at'])
    groups = {}
    for event in [*view['urgent'], *view['overdue']]:
        groups.setdefault((event['company_id'], event.get('opening_id')), []).append(event)
    tasks = []
    for events in groups.values():
        first = events[0]
        lines = ''.join(f'<li><strong>{esc(e["title"])}</strong><div class="task-meta">{esc(event_label(e))} · {esc(event_time_text(e))}</div><p>{esc(event_action(e))}</p></li>' for e in events)
        tasks.append(f'<div class="task"><h3>{company_link(first["company_id"], first["company"])}</h3><ul>{lines}</ul></div>')
    urgent_html = ''.join(tasks) or '<div class="empty">当前没有由现有日期触发的 P0；缺失日期的事项仍需核实。</div>'
    verify_html = ''.join(f'<div class="task"><h3>{company_link(e["company_id"], e["company"])} · {esc(e["title"])}</h3><p>{esc(e.get("action") or "核实日期和适用岗位")}</p><div class="task-meta">{esc(e.get("date_text") or event_time_text(e))} · 适用范围待确认</div></div>' for e in view['verify'])
    if verify_html:
        verify_html = f'<details class="panel"><summary>其他待核事项 · {len(view["verify"])} 项</summary>{verify_html}</details>'
    next_rows = [c for c in view['companies'] if c['batch']!='待判断' and c['effective']!='P0' and c['queue_candidate']][:view['rules']['next_company_count']]
    next_html = ''.join(f'<div class="task"><h3><span class="badge {esc(c["batch"])}">{esc(c["batch"])}</span>{company_link(c["id"], c["name"])}</h3><p>{esc(c["step"])}</p></div>' for c in next_rows) or '<p class="muted">当前没有待推进的候选公司；请按已投递岗位的通知跟进。</p>'
    reminders_html = ''.join(f'<div class="task"><h3>{company_link(r["company_id"], r["company"])}</h3><p>{esc(r.get("text"))}</p><div class="task-meta">{esc(pretty_date(r["due_at"])) if r.get("due_at") else "按下一步安排处理"}</div></div>' for r in view['reminders'] if r.get('action_scope') != 'opportunity') or '<p class="muted">暂无额外提醒。</p>'
    opportunities = {}
    for e in [*(e for c in view['companies'] for e in c['events'] if e['state']=='opportunity'), *(r for r in view['reminders'] if r.get('action_scope')=='opportunity')]:
        opportunities.setdefault(e['company_id'], []).append(e)
    opportunity_rows = []
    for items in opportunities.values():
        dates = list(dict.fromkeys(pretty_date(e['due_at']) for e in items if e.get('due_at')))
        opportunity_rows.append(f'<li>{company_link(items[0]["company_id"], items[0]["company"])} · {esc("、".join(dates) or "日期未定")} · 查看资料后再决定</li>')
    opportunities_html = '<details class="panel"><summary>招聘机会与旧线索 · '+str(len(opportunities))+' 家</summary><p class="small">未选定的机会不计P0；日期仅供筛选，不表示个人邀请。已过日期的资料不重复催办。</p><ul>'+''.join(opportunity_rows)+'</ul></details>' if opportunities else ''
    readiness = ''.join(f'<li><strong>{esc(r["version"])}</strong>：{esc(r["status"])}</li>' for r in view['readiness'])
    upcoming = [e for c in view['companies'] for e in c['events'] if e['state']=='upcoming']
    upcoming.sort(key=event_sort_key)
    upcoming_html = '<section class="panel"><h2>之后的节点</h2>' + ''.join(f'<div class="task"><h3>{company_link(e["company_id"], e["company"])}</h3><p>{esc(e["title"])}</p><div class="task-meta">{esc(event_time_text(e))}</div></div>' for e in upcoming) + '</section>' if upcoming else ''
    batches = []
    for batch, spec in view['rules']['batches'].items():
        cs = [c for c in view['companies'] if c['batch']==batch and not c.get('shelved')]
        cards = []
        for c in cs:
            meta = '、'.join(c['opening_states']) if c['opening_states'] else '公司线索 · 待筛具体岗位'
            meta_html = esc(meta)
            cards.append(f'<article class="company" id="company-{esc(c["id"])}" data-company-id="{esc(c["id"])}"><div><div class="company-name">{company_link(c["id"], c["name"])}</div><div class="small"><span class="badge {esc(c["effective"])}">{esc(c["effective"])}</span>{meta_html}</div></div><div><p>{esc(c["step"])}</p></div></article>')
        batches.append(f'<section class="batch"><div class="batch-title"><h2>{esc(batch)} · {esc(spec["label"])}</h2><span>{len(cs)} 家</span></div><p class="rule-line">{esc(spec["description"])}</p><div class="rows"><div class="company colhead"><div>公司与当前进度</div><div>下一步</div></div>{"".join(cards)}</div></section>')
    shelved = [c for c in view['companies'] if c.get('shelved')]
    archived_html = ('<details class="batch panel"><summary>暂不跟进 · ' + str(len(shelved)) + ' 家</summary><p class="small">保留历史申请与面试材料；出现新的在途岗位或招聘节点时重新展示。</p><ul>' + ''.join(f'<li id="company-{esc(c["id"])}" data-company-id="{esc(c["id"])}">{company_link(c["id"], c["name"])} · 历史记录保留</li>' for c in shelved) + '</ul></details>') if shelved else ''
    warnings = ''.join(f'<p class="notice">{esc(w)}</p>' for w in view['warnings'])
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>求职 · 下一步</title><style>{STYLE}</style></head><body><main>
<header><div><div class="eyebrow">求职进度</div><h1>求职 · 下一步</h1><p class="muted">先看近期事项；点击公司名称查看内推、流程和岗位资料。</p></div><div class="stamp">快照：{stamp.month} 月 {stamp.day} 日 {stamp:%H:%M} · 北京时间<br>本页只展示；更新与重新生成在 Codex 中完成。<br>刷新时按北京时间重算；请核对快照时间，旧页面需重新打开。</div></header>
{warnings}<div class="layout"><div><section class="panel"><h2>近期必须处理</h2>{urgent_html}</section>{verify_html}<section class="panel"><h2>接下来推进的 {len(next_rows)} 家</h2><p class="small">按基础批次与当前进度安排；公司线索须取得符合当前地域策略的具体 JD 后再决定实际投递。</p>{next_html}</section></div><aside><details class="panel"><summary>其他个人提醒</summary>{reminders_html}</details>{opportunities_html}{upcoming_html}<section class="panel"><h2>简历准备</h2><ul>{readiness}</ul><p class="small">按岗位要求选择中英文附件。</p></section><section class="panel"><h2>本轮分组口径</h2><p>基础批次按个人偏好设置；P0 是临时插队。最高意愿位于 P3，准备可提前开始。</p><p class="small">{view['record_count']} 条公司记录汇总为 {len(view['companies'])} 个展示项，保留原始来源。P3 是意愿候选，实际待遇和工时尚未逐公司核实。</p></section></aside></div>
{''.join(batches)}{archived_html}<footer><p>点击公司查看岗位、资料和来源；记录更新仍在 Codex 中完成。</p></footer></main></body></html>'''


def output_dir(root=ROOT):
    return root.parent / '06_复盘与看板'


def generate(root=ROOT, now=None):
    # 若生成期间又有记录保存，保留待刷新标记供下一次核对。
    pending = root / '.dashboard-pending'
    pending.touch(exist_ok=True)
    pending_mtime = pending.stat().st_mtime_ns
    view = build_view(root, now)
    destination = output_dir(root)
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / '投递看板.html'
    from company_details import render_details
    outputs = {destination / '公司详情.html': render_details(view, root), target: render(view)}
    for path, content in outputs.items():
        temporary = path.with_suffix('.html.tmp')
        temporary.write_text(content, encoding='utf-8')
        temporary.replace(path)
    if pending_mtime is not None and pending.exists() and pending.stat().st_mtime_ns == pending_mtime:
        pending.unlink()
    return target, view
