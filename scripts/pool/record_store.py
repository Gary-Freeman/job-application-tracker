"""本地规范记录的校验和单文件更新；不联网、不代替用户授权。"""
import copy
import fcntl
import json
import os
import tempfile
import uuid
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POOLS = ('companies', 'openings', 'roles')


def read_pools(root):
    return {name: json.loads((root / f'{name}.json').read_text()) for name in POOLS}


def valid_date(value):
    if value is None:
        return
    if len(value) == 10:
        date.fromisoformat(value)
    elif datetime.fromisoformat(value.replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('具体时刻必须包含时区')


def resolve_interview(record):
    info = copy.deepcopy(record.get('interview', {}))
    if info.get('milestone_id'):
        matches = [e for e in record.get('milestones', []) if e['id'] == info['milestone_id']]
        if len(matches) != 1:
            raise ValueError('面试必须引用唯一的岗位时间节点')
        info['scheduled_at'] = matches[0].get('due_at')
    return info


def validate(pools, root):
    companies, openings, roles = (pools[n]['records'] for n in POOLS)
    batches = json.loads((root/'priority_rules.json').read_text())['batches']
    for name, data in pools.items():
        title_key = {'companies': 'Company', 'openings': 'Opening', 'roles': 'Canonical Role'}[name]
        for identifier, record in data['records'].items():
            uuid.UUID(identifier)
            if not record.get('properties', {}).get(title_key):
                raise ValueError(f'{name}/{identifier} 缺少名称')
            for field in ('body_path', 'evidence_dir', 'interview_preparation_dir'):
                if not record.get(field):
                    continue
                path = (root / record[field]).resolve()
                if not path.is_relative_to(root.parent.resolve()) or not path.exists():
                    raise ValueError(f'{identifier} 的 {field} 无效：{record[field]}')
            for field in ('milestones', 'reminders'):
                ids = []
                for event in record.get(field, []):
                    ids.append(event['id'])
                    allowed_states = {'open', 'done', 'cancelled'} | ({'completed'} if field == 'reminders' else set())
                    if event.get('state', 'open') not in allowed_states:
                        raise ValueError(f'{identifier} 的事项状态无效')
                    scope = event.get('action_scope')
                    if scope is not None and scope not in ('personal', 'tracked', 'opportunity'):
                        raise ValueError(f'{identifier} 的行动范围无效')
                    if scope in ('personal', 'tracked') and not event.get('scope_source'):
                        raise ValueError(f'{identifier} 的个人行动或明确跟踪缺少范围依据')
                    linked = event.get('opening_id')
                    if linked and (linked not in openings or (name == 'companies' and identifier not in openings[linked]['properties'].get('Company', []))):
                        raise ValueError(f'{identifier} 的事项关联岗位无效')
                    valid_date(event.get('due_at'))
                if len(ids) != len(set(ids)):
                    raise ValueError(f'{identifier} 的 {field} 含重复 ID')
    for identifier, company in companies.items():
        batch = company['properties'].get('Execution Batch')
        if batch and (batch == 'P0' or batch not in batches):
            raise ValueError('基础批次无效；P0 只能由时间节点计算')
        target = company.get('display_with_company_id')
        if target and (target not in companies or target == identifier or companies[target].get('display_with_company_id')):
            raise ValueError('公司显示别名无效')
    allowed = {x['name'] for x in pools['openings']['schema']['Status']['options']}
    for identifier, record in openings.items():
        props = record['properties']
        if props.get('Status') not in allowed:
            raise ValueError(f'{identifier} 的申请状态无效')
        for field, targets in [('Company', companies), ('Canonical Role', roles)]:
            if any(i not in targets for i in props.get(field, [])):
                raise ValueError(f'{identifier} 的 {field} 关系无效')
        for part in ('start', 'end'):
            valid_date((props.get('Deadline') or {}).get(part))
        value = record.get('follow_up_date')
        valid_date(value.get('start') if isinstance(value, dict) else value)
        if record.get('interview', {}).get('milestone_id'):
            if 'scheduled_at' in record['interview']:
                raise ValueError('面试日期已有节点引用，不能再保存 scheduled_at')
            resolve_interview(record)
    return {name: len(data['records']) for name, data in pools.items()}


def update(change, root=ROOT, refresh=True):
    name, identifier = change['pool'], change['id']
    if name not in POOLS:
        raise ValueError('只允许更新 companies/openings/roles')
    event = change['event']
    date.fromisoformat(event['date'])
    if not all(event.get(k) for k in ('kind', 'source', 'note')):
        raise ValueError('变化事件必须包含 kind/source/note')
    path = root / f'{name}.json'
    with (root / '.pool-write.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        pools = read_pools(root)
        original_bytes = path.read_bytes()
        pools[name] = json.loads(original_bytes)
        current = pools[name]['records'].get(identifier)
        if current != change['before']:
            raise ValueError('目标记录已变化；重新读取并审阅差异后再更新')
        after = copy.deepcopy(change['after'])
        if not isinstance(after, dict):
            raise ValueError('不能通过此入口删除记录')
        old_events = (current or {}).get('events', [])
        if after.get('events', []) != old_events:
            raise ValueError('历史事件只能追加，不能由 after 改写')
        if name == 'companies' and (current or {}).get('priority', {}).get('locked_by_user'):
            changed = after['properties'].get('Execution Batch') != current['properties'].get('Execution Batch') or not after.get('priority', {}).get('locked_by_user')
            if changed and not change.get('explicit_user_batch_change'):
                raise ValueError('用户锁定的批次需要明确的新用户决定')
        after['events'] = [*old_events, copy.deepcopy(event)]
        pools[name]['records'][identifier] = after
        validate(pools, root)
        payload = (json.dumps(pools[name], ensure_ascii=False, indent=2) + '\n').encode()
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=root, prefix='.pool-', suffix='.tmp', delete=False) as file:
                temporary = Path(file.name)
                file.write(payload)
                file.flush()
                os.fsync(file.fileno())
            # 兼容尚未使用锁的写入者；不使用哈希。
            if path.read_bytes() != original_bytes:
                raise ValueError('规范文件在本次操作期间变化，已停止覆盖')
            os.chmod(temporary, path.stat().st_mode & 0o777)
            os.replace(temporary, path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
        if json.loads(path.read_text())['records'][identifier] != after:
            raise RuntimeError('保存后回读不一致')
        (root / '.dashboard-pending').touch()
        result = {'record_saved': True, 'pool': name, 'id': identifier, 'dashboard_refreshed': False,
                  'dashboard_pending': True}
        if refresh:
            try:
                from dashboard import generate
                target, _ = generate(root)
                result.update(dashboard_refreshed=True, dashboard_pending=(root / '.dashboard-pending').exists(), dashboard=str(target))
            except Exception as exc:
                result['dashboard_error'] = str(exc)
        return result
