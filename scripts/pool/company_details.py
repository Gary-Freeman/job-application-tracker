"""将公司正文及关联岗位材料汇成只读公司详情；不写入规范记录。"""
import hashlib
import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent / '.dashboard-deps'))
try:
    import mistune
except ImportError as exc:
    raise RuntimeError('缺少 Markdown 渲染依赖；在候选池目录运行 python3 -m pip install --no-compile --no-deps --target .dashboard-deps -r requirements-dashboard.txt') from exc

from dashboard import STYLE, esc, read_json, output_dir


def anchor(identifier):
    return 'company-' + str(identifier)


def document_id(path, root):
    return 'document-' + hashlib.sha256(str(path.relative_to(root.parent.resolve())).encode()).hexdigest()[:20]


def local_path(reference, root):
    path = (root / reference).resolve()
    if not path.is_relative_to(root.parent.resolve()):
        raise ValueError(f'资料路径不在本轮工作区内：{reference}')
    return path


def safe_href(raw, source, root, targets=None):
    """Allow navigation only; local links must stay inside the active campaign."""
    raw = html.unescape(str(raw)).strip()
    if any(ord(char) < 32 or ord(char) == 127 for char in raw):
        return None
    try:
        parsed = urlsplit(raw)
    except ValueError:
        return None
    if parsed.scheme.lower() in ('http', 'https'):
        if not parsed.hostname or parsed.username or parsed.password:
            return None
        return raw
    if parsed.scheme.lower() == 'mailto':
        return raw if parsed.path else None
    if parsed.scheme or parsed.netloc:
        return None
    path = (source.parent / unquote(parsed.path)).resolve() if parsed.path else source.resolve()
    if not path.is_relative_to(root.parent.resolve()) or not path.is_file():
        return None
    if targets and path in targets:
        return '#' + targets[path]
    relative = quote(os.path.relpath(path, output_dir(root)), safe='/')
    return relative + ('#' + quote(unquote(parsed.fragment), safe='/') if parsed.fragment else '')


def recruitment_link_label(raw):
    """Describe the saved link's source without assuming it is an official site."""
    try:
        host = (urlsplit(html.unescape(str(raw))).hostname or '').lower()
    except ValueError:
        return '招聘入口'

    def under(domain):
        return host == domain or host.endswith('.' + domain)

    if any(under(domain) for domain in ('edu.cn', '91wllm.cn', 'bysjy.com.cn', '91job.org.cn', 'xujc.com')):
        return '学校招聘公告'
    if under('linkedin.com'):
        return 'LinkedIn招聘信息'
    if any(under(domain) for domain in ('shushuqiuzhi.com', 'chaojijianli.com', 'wondercv.com', 'upjianli.com', 'yingjiesheng.com')):
        return '第三方招聘信息'
    if any(under(domain) for domain in ('51job.com', 'mokahr.com', 'zhiye.com', 'hotjob.cn', 'jobs.feishu.cn', 'myworkdayjobs.com', 'greenhouse.io', 'zhaopin.com', 'chinahr.com', 'liepin.com', 'hrtps.com')):
        return '招聘投递平台'
    return '招聘入口'


def link(label, raw, source, root, targets=None, trusted_label=False):
    if '官网' in label:
        label = re.sub(r'招聘官网|校招官网|官网', recruitment_link_label(raw), label)
    href = safe_href(raw, source, root, targets)
    text = label if trusted_label else esc(label)
    if not href:
        return text + '<span class="small">（链接不可用或资料未在本地保存）</span>'
    external = ' target="_blank" rel="noopener noreferrer"' if urlsplit(href).scheme else ''
    return f'<a href="{esc(href)}"{external}>{text}</a>'


class Renderer(mistune.HTMLRenderer):
    def __init__(self, source, root, targets):
        super().__init__(escape=True)
        self.source, self.root, self.targets = source, root, targets

    def link(self, text, url, title=None):
        return link(text, url, self.source, self.root, self.targets, trusted_label=True)

    def image(self, text, url, title=None):
        # 图片保留为用户主动打开的链接；页面不自动请求远端媒体。
        return self.link('查看图片：' + text, url, title)

    def heading(self, text, level, **attrs):
        level = min(level + 2, 6)
        return f'<h{level}>{text}</h{level}>\n'


def markdown(text, source, root, targets):
    return mistune.create_markdown(renderer=Renderer(source, root, targets), plugins=['table','strikethrough','url'])(text)


def referral_excerpt(text):
    # 常用区聚焦渠道信息；含内部记录 ID 的段落仍完整保留在正文中。
    return '\n'.join(line for line in text.splitlines()
                     if re.search(r'内推|推荐码|渠道码|recommendCode|referralCode',line,re.I)
                     and not re.search(r'规范记录\s*ID|主记录\s*ID|岗位记录\s*ID',line,re.I))


LABELS = {
    'Company':'公司','Careers':'招聘入口','Industry':'行业','Why':'关注理由',
    'Company Priority':'历史公司评级','Execution Batch':'基础处理批次',
    'Opening':'岗位','Status':'当前状态','Application':'申请入口','Source':'来源',
    'Location':'工作地点','Season':'招聘季','Role Type':'岗位类型','Target Cohort':'毕业届别',
    'Deadline':'网申截止','Last Checked':'最近核查','Opening Priority':'历史机会评级',
    'Practice / Business Line':'业务线','Notes':'备注','JD Fit Override':'具体 JD 匹配判断',
    'Canonical Role':'规范岗位分类','Base Fit':'分类匹配度','Resume Version':'分类建议简历',
    'next_action':'下一步','follow_up_date':'跟进日期','status_evidence':'状态依据',
    'application_receipt':'投递回执','submission':'提交记录','closure_reason':'关闭原因',
    'field_provenance':'字段依据','evidence_dir':'资料目录','record_kind':'记录类型',
    'application_policy':'申请规则','assessment_kind':'判断性质','assessed_at':'判断日期',
    'intent':'意愿','reason':'理由','basis':'判断依据','evidence':'证据','current_check':'最近核查',
    'pilot_candidate':'试水候选','pilot_admission':'试水准入核查','order':'批内顺序',
    'locked_by_user':'用户指定','date':'日期','kind':'记录类型','note':'说明','text':'事项',
    'due_at':'时间','state':'记录状态','title':'事项','action':'行动','applicability':'适用范围',
    'checked_at':'核查日期','source':'来源','source_kind':'来源类型','url':'链接',
    'source_last_edited_at':'来源更新时间','fetched_at':'入库时间','page_id':'来源 ID',
    'reference':'依据位置','from':'原值','to':'新值','deadline_source':'截止依据',
    'deadline_applicability':'截止适用范围','milestones':'时间节点','reminders':'提醒',
    'events':'变化记录','eligibility':'资格核查',
}


def value_html(value, root, targets):
    if value is None or value == '' or value == []:
        return '<span class="muted">未记录</span>'
    if isinstance(value, bool):
        return '是' if value else '否'
    if isinstance(value, dict):
        if 'derived_from' in value:
            return '<span class="muted">由关联分类计算</span>'
        if 'start' in value and 'end' in value:
            return esc(value.get('start') or '未记录') + (f' 至 {esc(value["end"])}' if value.get('end') else '')
        return fields(value, root, targets)
    if isinstance(value, list):
        return '<ul>' + ''.join('<li>'+value_html(v,root,targets)+'</li>' for v in value) + '</ul>'
    text = str(value)
    if text.startswith(('http://','https://','mailto:')):
        return link(text,text,root/'companies.json',root,targets)
    return esc(text).replace('\n','<br>')


def fields(values, root, targets):
    return '<dl class="record-fields">' + ''.join(f'<dt>{esc(LABELS.get(k,k))}</dt><dd>{value_html(v,root,targets)}</dd>' for k,v in values.items()) + '</dl>'


def collect(root, view):
    companies = read_json(root/'companies.json')['records']
    openings = read_json(root/'openings.json')['records']
    groups, targets = {}, {}
    for c in view['companies']:
        ids = [c['id'], *[cid for cid,r in companies.items() if r.get('display_with_company_id')==c['id']]]
        related = {oid:r for oid,r in openings.items() if set(r['properties'].get('Company',[])) & set(ids)}
        docs, missing, attachments = {}, [], {}

        def add_doc(reference):
            if not reference:
                return
            path = local_path(reference,root)
            if not path.is_file():
                missing.append(reference)
                return
            if path not in docs:
                docs[path] = path.read_text(encoding='utf-8')
                targets[path] = document_id(path,root)

        for cid in ids:
            add_doc(companies[cid].get('body_path'))
        # 公司正文已指向的本地文章并入阅读目录；只跟随这一层，不递归抓取外链。
        for path, text in list(docs.items()):
            for reference in re.findall(r'\[[^\]\n]+\]\(([^)\n]+\.md)\)', text):
                linked = (path.parent / unquote(reference)).resolve()
                if linked.is_relative_to((root/'正文').resolve()) and not linked.is_relative_to((root/'正文/公司').resolve()) and linked.is_file():
                    add_doc(str(linked))
        for oid,r in related.items():
            add_doc(r.get('body_path'))
            directory = r.get('evidence_dir')
            if directory:
                path = local_path(directory,root)
                if not path.is_dir():
                    missing.append(directory)
                    continue
                for file in sorted(path.rglob('*')):
                    if not file.is_file() or file.name.startswith('.'):
                        continue
                    file = local_path(file,root)
                    if file.suffix.lower()=='.md':
                        add_doc(file)
                    else:
                        attachments[file] = oid
        groups[c['id']] = {'records':{cid:companies[cid] for cid in ids},'openings':related,'documents':docs,'missing':missing,'attachments':attachments}
    return groups, targets


DETAIL_STYLE = '''
a{color:#205886;text-decoration:underline;text-underline-offset:3px;overflow-wrap:anywhere}a:hover{color:#102f55}a:focus-visible,summary:focus-visible{outline:3px solid #c88721;outline-offset:4px}.company-detail{display:none}.company-detail:target,.company-detail:has(:target){display:block}main:has(.company-detail:target,.company-detail :target)>.no-selection{display:none}.detail-top{display:flex;justify-content:space-between;gap:20px;align-items:center;margin-bottom:22px}.detail-top p{margin:0}.company-detail>header{margin-top:22px}.record-fields{display:grid;grid-template-columns:minmax(100px,160px) minmax(0,1fr);gap:8px 20px;margin:10px 0}.record-fields dt{font-size:14px;color:#54667b}.record-fields dd{margin:0;min-width:0;overflow-wrap:anywhere}.record-fields .record-fields{grid-template-columns:minmax(90px,130px) minmax(0,1fr);border-left:2px solid #e4eaf1;padding-left:14px}.document{margin:18px 0;border-top:1px solid #dce4ed;padding-top:18px}.document h3,.document h4{margin:20px 0 10px}.document h5,.document h6{font-size:16px;margin:16px 0 8px}.document blockquote{margin:12px 0;border-left:3px solid #aabacc;padding:4px 16px;color:#4c6077}.document table{display:block;overflow-x:auto;max-width:100%;border-collapse:collapse;margin:15px 0}.document th,.document td{border:1px solid #d4dfeb;padding:10px 12px;min-width:105px;vertical-align:top}.document th{background:#eff4fa}.document pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f2f5f8;padding:14px;border-radius:5px}.document code,.referrals code{font-family:ui-monospace,monospace;background:#e8eef6;border-radius:3px;padding:2px 5px;overflow-wrap:anywhere}.referrals code{font-size:17px;color:#183f6a;user-select:all}.document-source{font-size:14px;color:#526275;margin-bottom:12px}.quick-links{display:flex;flex-wrap:wrap;gap:12px 24px;margin:12px 0}.reading-nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin:14px 0 24px}.opening{margin:24px 0;border-top:3px solid #c7d8eb;padding-top:20px}.opening>h3{font-size:20px}.history{margin-top:16px;border-top:1px solid #dce4ed;padding-top:12px}summary{cursor:pointer;font-weight:600;padding:8px 0}.doc-list a{font-size:15px}.detail-note{font-size:14px;color:#586b7f}.company-detail section[id],.document[id],.opening[id]{scroll-margin-top:18px}@media(max-width:650px){.record-fields,.record-fields .record-fields{grid-template-columns:1fr;gap:3px}.record-fields dd{margin-bottom:12px}.detail-top{display:block}}@media print{details{display:block}a{color:inherit}.reading-nav,.detail-top{display:none}}
'''


DETAIL_STYLE += '''
main{max-width:1120px}.company-detail>header{margin-bottom:22px}.next-step{font-size:18px;line-height:1.75;margin-bottom:14px}.opening-heading{display:flex;align-items:baseline;justify-content:space-between;gap:14px}.opening-heading h3{font-size:19px}.opening{margin:22px 0 0;padding-top:18px;border-top:1px solid #dce4ed}.preferences{padding-left:24px}.preferences li{margin:10px 0}.preferences .small{display:block}.support{border-top:1px solid #e0e6ef;margin-top:12px;padding-top:4px}.support>summary{padding:12px 0;font-weight:550}.support .opening{margin-top:12px}.supporting>h2{margin-bottom:6px}.timeline{list-style:none;padding:0}.timeline li{margin:16px 0}.timeline time{font-size:14px;color:#586b7f}.document-reader{display:none;margin-top:24px}.document-reader:target{display:block}.document-reader h2{margin-top:18px}.key-dates{padding:12px 16px;background:#fff8e9;border-left:3px solid #b26d0e}.quick-links:empty{display:none}@media(max-width:650px){.opening-heading{align-items:start}.next-step{font-size:17px}.detail-top{display:block}.detail-top p{margin-top:8px}}
'''


DETAIL_STYLE += '''
.support .support{margin-left:20px}
@media(max-width:650px){.support .support{margin-left:14px}}
'''


def document_title(path, text, company_paths):
    if path in company_paths:
        return '公司招聘说明与内推资料'
    title = re.search(r'^#\s+(.+)', text, re.M)
    return title.group(1).strip() if title else re.sub(r'-[0-9a-f]{8}$', '', path.stem).replace('_', ' · ')


def opening_links(op, root, targets):
    """Keep usable URLs beside their application, with the original node context."""
    source = root / 'openings.json'
    items, seen = [], set()

    def add(label, url):
        if not isinstance(url, str) or not url.startswith(('https://', 'http://')) or url in seen:
            return
        seen.add(url)
        items.append(link(label, url, source, root, targets))

    add('岗位申请入口', op['properties'].get('Application'))
    for key, label in [('assessment', '笔试／测评入口'), ('interview', '面试入口')]:
        info = op.get(key) or {}
        node = next((m for m in op.get('milestones', []) if m.get('id') == info.get('milestone_id')), {})
        context = node.get('due_at') or info.get('received_at') or ''
        ended = info.get('completed_at') or node.get('state') in ('done','completed','cancelled') or op['properties'].get('Status') == '关闭'
        suffix = (' · 历史' if ended else '') + (f' · 原记录 {context}' if context else '')
        add(label + suffix, info.get('meeting_url') or info.get('entry') or info.get('url'))
        if key == 'interview' and info.get('meeting_id'):
            items.append('会议号：<code>' + esc(info['meeting_id']) + '</code>')
    for node in op.get('milestones', []):
        label = node.get('title') or '节点入口'
        if node.get('state') in ('done','completed','cancelled'):
            label += ' · 历史'
        if node.get('due_at'):
            label += ' · 原定 ' + str(node['due_at'])
        add(label, node.get('meeting_url') or node.get('url'))
    receipt = op.get('application_receipt') or {}
    add('申请进度', receipt.get('status_url'))
    return '<div class="quick-links">' + ''.join('<span>'+item+'</span>' for item in items) + '</div>'


def render_details(view, root):
    from urllib.parse import parse_qs
    from dashboard import pretty_date, event_time_text, event_label, event_sort_key
    groups, all_targets = collect(root, view)
    roles = read_json(root/'roles.json')['records']
    sections = []
    for c in view['companies']:
        g, cid = groups[c['id']], c['id']
        # 同一资料可能被多家公司引用；锚点保留所在公司的阅读上下文。
        targets = {path: all_targets[path] + '-' + cid for path in g['documents']}
        company_paths = [local_path(r['body_path'],root) for r in g['records'].values() if r.get('body_path')]
        current = [(oid,op) for oid,op in g['openings'].items() if op['properties'].get('Status') != '关闭' and op.get('record_kind') != 'business_line_lead']
        current.sort(key=lambda item: item[1]['properties'].get('Status') not in view['rules']['submitted_statuses'])
        other = [(oid,op) for oid,op in g['openings'].items() if oid not in {i for i,_ in current}]
        quick = []
        seen_urls = set()
        for record in g['records'].values():
            url = record['properties'].get('Careers')
            if url and url not in seen_urls:
                quick.append(link(recruitment_link_label(url),url,root/'companies.json',root,targets))
                seen_urls.add(url)
        for path in company_paths:
            for label, url in re.findall(r'\[([^\]\n]+)\]\(([^)\n]+)\)', g['documents'].get(path,'')):
                if re.search(r'招聘官网|校招官网|投递入口|网申入口|申请入口',label) and url.startswith(('https://','http://')) and url not in seen_urls:
                    quick.append(link(label,url,path,root,targets))
                    seen_urls.add(url)
        for event in c['events']:
            if event['state'] == 'opportunity':
                continue
            url = event.get('entry')
            if url and url not in seen_urls:
                quick.append(link(event['title']+' · 办理／核实入口',url,root/'openings.json',root,targets))
                seen_urls.add(url)
        if company_paths:
            quick.append(f'<a href="#{targets[company_paths[0]]}">招聘说明与内推资料</a>')

        def opening_card(oid, op):
            props = op['properties']
            preferences = op.get('application_preferences', [])
            title = props.get('Opening','岗位').split('｜',1)[-1]
            if preferences:
                title = f'{title} · {len(preferences)} 个志愿'
            state = props.get('Status','待确认')
            meta = ' · '.join(dict.fromkeys(str(props[k]) for k in ['Location','Season'] if props.get(k)))
            choice_items = []
            for choice in sorted(preferences, key=lambda x: x.get('rank', x.get('order', 0))):
                name = choice.get('title') or '—'.join(str(choice[k]) for k in ('business_line', 'sub_business_line') if choice.get(k))
                location = choice.get('location') or choice.get('city') or ''
                detail = ' · '.join(str(v) for v in (location, choice.get('role_intent')) if v)
                if not name:
                    name, detail = detail or '志愿信息待补充', ''
                choice_items.append(f'<li>{esc(name)} <span class="small">{esc(detail)}</span></li>')
            choices = '<ol class="preferences">' + ''.join(choice_items) + '</ol>' if preferences else ''
            step = op.get('next_action')
            step_html = f'<p class="opening-step">{esc(step)}</p>' if step and step != c['step'] else ''
            selected = {k:props[k] for k in ['Target Cohort','JD Fit Override','Deadline'] if props.get(k) and (k!='Deadline' or props[k].get('start'))}
            route = list(dict.fromkeys(roles[r]['properties']['Default Resume'] for r in props.get('Canonical Role',[]) if r in roles))
            if route:selected['Resume Version'] = route
            notes = f'<p>{esc(props["Notes"])}</p>' if props.get('Notes') else ''
            documents=[]
            for path in g['documents']:
                if (op.get('body_path') and path == local_path(op['body_path'],root)) or (op.get('evidence_dir') and path.is_relative_to(local_path(op['evidence_dir'],root))):
                    name = re.sub(r'^\d+_', '', re.sub(r'-[0-9a-f]{8}$','',path.stem))
                    documents.append(f'<a href="#{targets[path]}">{esc(name)}</a>')
            files=[link(path.name,str(path),root/'openings.json',root,targets) for path,owner in g['attachments'].items() if owner==oid]
            receipt = op.get('application_receipt') or op.get('submission') or {}
            filename = receipt.get('resume_last_observed_filename') or receipt.get('resume_file')
            material = f'<p>附件记录：{esc(filename)}</p>' if filename else ''
            detail = f'{fields(selected,root,targets)}{notes}{material}<div class="quick-links">{"".join(documents)}</div>'
            if files:detail += '<p>本地附件：' + ' · '.join(files) + '</p>'
            return f'<article class="opening" id="opening-{esc(oid)}"><div class="opening-heading"><h3>{esc(title)}</h3><span class="badge">{esc(state)}</span></div><p class="small">{esc(meta)}</p>{choices}{step_html}{opening_links(op,root,targets)}<details class="support"><summary>岗位说明与材料</summary>{detail}</details></article>'

        current_html = ''.join(opening_card(oid,op) for oid,op in current) or '<p class="muted">尚无正在推进的具体岗位。</p>'
        other_html = '<details class="support"><summary>其他方向与历史岗位 · '+str(len(other))+'</summary>'+''.join(opening_card(oid,op) for oid,op in other)+'</details>' if other else ''
        dates = []
        for event in sorted(c['events'], key=event_sort_key):
            if event['state'] not in ['urgent','upcoming','overdue']:
                continue
            label = event_label(event) + ' · '
            dates.append(f'<li><strong>{esc(label+event_time_text(event))}</strong> · {esc(event["title"])}</li>')
        dates_html = '<div class="key-dates"><h3>关键时间</h3><ul>'+''.join(dates)+'</ul></div>' if dates else ''
        opportunities = [e for e in c['events'] if e['state']=='opportunity']
        opportunities_html = '<details class="support"><summary>未选定的招聘机会与旧日期 · '+str(len(opportunities))+'</summary><ul>'+''.join('<li>'+esc(e['title'])+' · '+esc(pretty_date(e.get('due_at')))+'<p>'+esc(e.get('action') or '筛选时再核实')+'</p>'+ (link('查看原入口',e['entry'],root/'companies.json',root,targets) if e.get('entry') else '')+'</li>' for e in opportunities)+'</ul></details>' if opportunities else ''
        reminders = list(dict.fromkeys(r.get('text','') for r in view['reminders'] if r.get('company_id')==cid and r.get('text')))
        reminders_html = '<details class="support"><summary>其他提醒 · '+str(len(reminders))+'</summary><ul>'+''.join('<li>'+esc(x)+'</li>' for x in reminders)+'</ul></details>' if reminders else ''

        # 内推只列去重后的入口，不把命中关键词的整段记录复制到首屏。
        referrals = {}
        for path,text in g['documents'].items():
            if path not in company_paths and not path.is_relative_to((root/'正文').resolve()):
                continue
            for label,url in re.findall(r'\[([^\]\n]+)\]\(([^)\n]+)\)',text):
                query = parse_qs(urlsplit(url).query)
                code = (query.get('recommendCode') or query.get('referralCode') or [''])[0]
                if code or ('内推' in label and url.startswith(('https://','http://'))):
                    referrals.setdefault(url,(f'内推码 {code}' if code else label,path))
        referral_items = []
        for record in g['records'].values():
            contact = record.get('referral_contact') or {}
            if contact.get('referral_code'):
                item = '<li>内推码：<code>'+esc(contact['referral_code'])+'</code>'
                for key in ('received_at', 'channel', 'restriction', 'state'):
                    if contact.get(key):
                        item += '<p class="small">'+esc(contact[key])+'</p>'
                referral_items.append(item+'</li>')
        referral_items.extend('<li>'+link(label,url,path,root,targets)+'</li>' for url,(label,path) in referrals.items())
        # 纯文本内推码也提供入口；带上原章节和来源，不把历史码当成新码。
        seen_lines = set()
        for path in company_paths:
            heading = ''
            for line in g['documents'].get(path,'').splitlines():
                if line.startswith('#'):
                    heading = line.lstrip('# ').strip()
                if not re.search(r'(?:内推码|推荐码|渠道码)[^\n]{0,30}[A-Za-z0-9]{3,}',line) or 'http' in line or line in seen_lines:
                    continue
                seen_lines.add(line)
                referral_items.append('<li>'+markdown(line,path,root,targets)+'<p class="small">'+esc(heading)+' · '+link('原资料','#'+targets[path],path,root,targets)+'</p></li>')
        referral_html = ''
        if referral_items:
            referral_html = '<div class="referrals"><h3>内推与渠道</h3><ul>'+''.join(referral_items)+'</ul><p class="small">按原资料日期和渠道限制核对；保留的入口不代表当前有效或已生效。</p></div>'

        library=[]
        documents=[]
        for path,text in g['documents'].items():
            title = document_title(path,text,company_paths)
            is_job_doc = any(op.get('evidence_dir') and path.is_relative_to(local_path(op['evidence_dir'],root)) or op.get('body_path') and path == local_path(op['body_path'],root) for op in g['openings'].values())
            if not is_job_doc:
                library.append(f'<li><a href="#{targets[path]}">{esc(title)}</a></li>')
            documents.append(f'<article class="document document-reader panel" id="{targets[path]}"><a class="small" href="#{anchor(cid)}">← 返回公司概览</a><h2>{esc(title)}</h2><p class="small">资料保留原日期；当前申请进度以概览为准。</p>{markdown(text,path,root,targets)}</article>')
        library_html = '<details class="support"><summary>招聘资料目录 · '+str(len(library))+'</summary><ul class="doc-list">'+''.join(library)+'</ul></details>' if library else ''
        events = [e for r in g['records'].values() for e in r.get('events',[])] + [e for op in g['openings'].values() for e in op.get('events',[])]
        history = list(dict.fromkeys((str(e.get('date','')),str(e.get('note') or e.get('text') or '')) for e in events if e.get('note') or e.get('text')))
        history.sort(key=lambda x:x[0],reverse=True)
        history_html = '<details class="support"><summary>变化经过 · '+str(len(history))+'</summary><ul class="timeline">'+''.join(f'<li><time>{esc(day)}</time><p>{esc(note)}</p></li>' for day,note in history)+'</ul></details>' if history else ''
        notes = f'<details class="support"><summary>为什么放在这一批</summary><p>{esc(c["reason"])}</p><p class="small">{esc(c["check"])}</p></details>'
        missing = '<p class="notice">部分资料尚未保存在本地，请在 Codex 中核对。</p>' if g['missing'] else ''
        statuses = '、'.join(dict.fromkeys(op['properties'].get('Status','待确认') for _,op in current)) or ('已有申请已结束' if any(op['properties'].get('Status') == '关闭' for op in g['openings'].values()) else '公司线索')
        batch = c['effective']+' · '+('基础批次待判断' if c['batch']=='待判断' else view['rules']['batches'][c['batch']]['label'])
        sections.append(f'''<section class="company-detail" id="{anchor(cid)}">
<header><div><div class="eyebrow">{esc(batch)}</div><h1>{esc(c['name'])}</h1><p class="muted">{esc(statuses)}</p></div><a href="投递看板.html#{anchor(cid)}">返回看板</a></header>
<section class="panel overview"><h2>当前进度与下一步</h2><p class="next-step">{esc(c['step'])}</p>{dates_html}<div class="quick-links">{''.join(quick)}</div>{current_html}{referral_html}</section>
<section class="panel supporting" id="{anchor(cid)}-documents"><h2>需要时再看</h2>{other_html}{opportunities_html}{library_html}{reminders_html}{notes}{history_html}{missing}</section>
{''.join(documents)}</section>''')
    return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>公司资料 · 秋招看板</title><style>{STYLE}{DETAIL_STYLE}</style></head><body><main>
<div class="detail-top"><a href="投递看板.html">← 投递看板</a><p class="small">更新于 {esc(pretty_date(view['generated_at']))} · 北京时间</p></div>
<p class="no-selection empty">请从投递看板点击公司名称查看资料。</p>{''.join(sections)}</main></body></html>'''
