"""查询、校验本地候选池，按明确变更单更新记录，或生成只读看板；不联网。"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(kind):
    return json.loads((ROOT / f'{kind}.json').read_text())


def norm(value):
    return re.sub(r'\s+', '', value).lower()


def find_roles(query):
    matches, exact = [], []
    for identifier, record in load('roles')['records'].items():
        props = record['properties']
        names = [props['Canonical Role'], *props['Aliases / Keywords'].split('；')]
        effective = dict(props)
        for override in record.get('alias_overrides', []):
            if norm(override['alias']) == norm(query):
                effective.update({k: v for k, v in override.items() if k != 'alias'})
        result = {'id': identifier, 'properties': effective, 'alias_overrides': record.get('alias_overrides', [])}
        if any(norm(query) == norm(name) for name in names):
            exact.append(result)
        elif any(norm(query) in norm(name) for name in names):
            matches.append(result)
    return exact or matches


def opening_view(identifier):
    record = load('openings')['records'][identifier]
    props = record['properties']
    roles = load('roles')['records']
    # 只在读取时计算，避免 rollup 成为可独立编辑的第二份映射。
    rollups = {field: list(dict.fromkeys(roles[rid]['properties'][target] for rid in props['Canonical Role']))
               for field, target in [('Base Fit', 'Fit Tier'), ('Resume Version', 'Default Resume')]}
    result = {'id': identifier, **record, 'resolved_rollups': rollups}
    if record.get('interview'):
        from record_store import resolve_interview
        result['resolved_interview'] = resolve_interview(record)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['role', 'opening', 'company', 'queue', 'dashboard', 'validate', 'update'])
    parser.add_argument('query', nargs='?', help='名称关键词或完整 UUID')
    parser.add_argument('--defer-dashboard', action='store_true', help='仅用于 update：立即保存，操作结束时统一运行 dashboard')
    args = parser.parse_args()
    if args.defer_dashboard and args.kind != 'update':
        parser.error('--defer-dashboard 仅用于 update')
    if args.kind == 'validate':
        from record_store import read_pools, validate
        result = {'valid': True, 'counts': validate(read_pools(ROOT), ROOT)}
    elif args.kind == 'update':
        if not args.query:
            parser.error('update 需要本地 JSON 变更单路径')
        from record_store import update
        result = update(json.loads(Path(args.query).read_text()), refresh=not args.defer_dashboard)
    elif args.kind in ('queue', 'dashboard'):
        from dashboard import build_view, generate
        if args.kind == 'dashboard':
            path, view = generate()
            result = {'path': str(path), 'generated_at': view['generated_at'], 'counts': view['counts'], 'urgent_events':len(view['urgent']), 'overdue_events':len(view['overdue']), 'p0_events':len(view['urgent'])+len(view['overdue']), 'verify_events':len(view['verify'])}
        else:
            result = build_view()
    elif not args.query:
        parser.error('role / opening / company 查询需要关键词或 UUID')
    elif args.kind == 'role':
        result = find_roles(args.query)
    else:
        kind, field = ('openings', 'Opening') if args.kind == 'opening' else ('companies', 'Company')
        rows = load(kind)['records']
        ids = [i for i, r in rows.items() if i == args.query or norm(args.query) in norm(r['properties'][field])]
        result = [opening_view(i) if args.kind == 'opening' else {'id': i, **rows[i]} for i in ids]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if isinstance(result, dict) and result.get('dashboard_error'):
        raise SystemExit('规范记录已保存，但看板刷新失败；修复后只重跑 dashboard，不重复提交变更单。')


if __name__ == '__main__':
    main()
