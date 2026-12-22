# Daily Audit and Pipeline Review

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

## Purpose

Use for requested pipeline reviews. Read mail only with explicit authorization for the account and scope. Report inaccessible folders as unchecked. Never send, forward, delete, or open a test from a review.

This reference describes checks, not the scheduling configuration. Do not create, update, pause, or delete recurring jobs, reminders, scripts, or scheduled monitors unless the user explicitly asks to change the automation itself.

## Action Scope and Daily Timing Audit

Before mail or historical backfill, reconcile all records for action ownership, terminal applications and duplicate reminders. Personal invitations, selected concrete applications and explicitly tracked projects are actions. Unselected public schedules and sourcing leads remain collapsed opportunities, even when previously saved as milestones/reminders. Follow the local pool guide for action_scope/scope_source and legacy defaults. An invitation with unresolved Opening association stays personal at company scope; do not guess the Opening or downgrade it to an opportunity.

A rejected/ended application closes only its unfinished linked work: cancel obsolete tests/interviews/material requests, clear stale follow_up_date, and update next_action and the company summary through pool.py update. Preserve completed work, source dates and history. Other projects require an independent invitation or explicit tracking basis to remain personal reminders. Remove only duplicate follow-ups, not distinct dates/actions; show each application as one card with all remaining dates.

Then run pool.py queue and dashboard using current Beijing time, without filtering by file modification. priority_rules.json defines thresholds and checkpoints. All unfinished actions from today through day 7 inclusive are P0, including dated reminders/follow-ups and uncertain source, date, eligibility or applicability. Unresolved overdue personal actions remain P0; recommendations are not hard deadlines. Mail failure must not block local refresh. Check the P0 set on the homepage, company markers and detail dates. Verify near/overdue uncertain personal actions at their original source; failed verification remains P0. After mail/dialogue updates, repeat closeout, deduplication, validation and the necessary refresh.

Only if reminders are explicitly configured, group notifications by application and deduplicate against delivered reminders.

## Source Files

Start with the requested IDs in `03_候选池/openings.json`. Inspect the following evidence only when a relevant event, route/readiness check, or conflict calls for it:

- `04_正式投递/*/*/05_投递记录.md`
- `04_正式投递/*/*/04_HR沟通.md`
- `04_正式投递/*/*/01_JD分析.md`
- `04_正式投递/*/*/02_简历修改建议.md`
- `05_笔试面试准备/*/*/笔试备考.md` when present, or the actual preparation note linked by the record
- Actual preparation files in the relevant `05_笔试面试准备/<Track>/<job>/`, including topic-based answers and `面试复盘/<日期_轮次>/` Q&A/interviewer notes; use existing filenames and legacy review files where present
- `06_复盘与看板/相似岗位参考索引.md` when present
- `00_主控与策略/02_职位到简历版本映射.md`

Read the affected personal fact only when a fact-consistency question arises:

- `01_事实与素材/01_个人经历素材库.md`
- `01_事实与素材/02_简历事实核查清单.md`

Do not inspect `.docx` resumes for this process. If resume wording matters, inspect the PDF or Markdown records according to the resume file boundary.
For a BOSS application where exact wording matters, use `02_简历版本/BOSS_唯一在线版/00_BOSS在线简历完整版.md` as the single online-resume source.

## Resume Route and Readiness Check

For every active selected role, verify the route recorded in `01_JD分析.md`, `02_简历修改建议.md`, or `05_投递记录.md` against the current mapping:

```markdown
## 简历路由与就绪检查

| 岗位 | 渠道 | 固定路由 | 版本是否就绪 | 实际使用版本 / BOSS 在线版 | 是否一致 | 下一步 |
|---|---|---|---|---|---|---|
```

Rules:

- BOSS online applications use the single approved BOSS Markdown source; do not assign BOSS an R label.
- Attachment applications select the nearest ready fixed version. Read R1/R2/R3 activation and artifact readiness from the current version index; do not infer a frozen state from historical notes or templates.
- Do not recommend per-company resumes, project swaps, bullet reordering, or JD-keyword insertion as a routine follow-up.
- If the routed version is not ready, flag the gap. Do not mark the role application-ready merely because an old resume master exists.
- Record the exact file/version actually used only when supported by the application record or attachment inventory.

## Job Status Unifier

Compare the canonical current status with external evidence and historical events; these are not three independently editable status sources:

- Main application record: target ID in `03_候选池/openings.json`; `05_投递记录.md` is dated history only
- HR communication record: `04_正式投递/<Track>/<Company_Position-Name_Platform>/04_HR沟通.md`
- Assessment preparation, when present: `05_笔试面试准备/<Track>/<Company_Position-Name_Platform>/笔试备考.md` and linked invitation/completion evidence
- Interview package: actual preparation and dated review files under `05_笔试面试准备/<Track>/<Company_Position-Name_Platform>/`, including existing legacy names

Use this structure:

```markdown
## 求职状态统一器

| 岗位 | 岗位主记录状态 | 04_HR沟通最新动作 | 笔试／面试准备证据 | 统一后建议状态 | 冲突说明 | 建议修正 |
|---|---|---|---|---|---|---|
```

Rules:

- Compare actual source, matching application, event time and directly supported facts; no filename automatically outranks a newer verified email or explicit user correction. Preserve unresolved conflicts.
- Treat `openings.json` as the only current status field to update after review; preserve `05_投递记录.md` as historical evidence.
- Treat `05_笔试面试准备/<Track>/<job>/` as preparation evidence, not as a replacement for the main status record.
- A review alone does not authorize inferred status corrections. Clear new user reports or supplied progress evidence follow the main skill's Automatic Local Recording rule only when enabled; report actual changes. For unresolved conflicts, preserve known evidence and ask only about the disputed field.
- Treat any ASu `/offer` HTML as a derived snapshot. It cannot override or independently advance a local status.

## Fact-Consistency Check

Every scoped review should include a fact-consistency check when the relevant facts appear in the source records.

Prioritize:

- 到岗时间
- 城市意向
- 实习周期
- 每周出勤
- 是否接受异地
- 远程 / 线下安排
- 当前状态
- 下一步动作
- 跟进日期

Use this structure:

```markdown
## 事实口径冲突检查

| 事实项 | 当前进程口径 | 个人素材库 / 岗位记录口径 | 是否冲突 | 建议修正 |
|---|---|---|---|---|
```

## Main Record vs Preparation Evidence Check

For a review covering assessments or interviews, compare the canonical record with the relevant invitation, completion evidence and available preparation notes. Read actual files; optional templates need not exist. Check assessment deadlines, confirmed duration and user-planned completion separately. Public schedules do not prove a personal invitation; practice completion does not prove formal assessment completion. Keep drills and wrong-answer details off the dashboard, which only needs key times and next actions.

Source pairing:

- Main record: target ID in `03_候选池/openings.json`
- HR record: `04_正式投递/<Track>/<Company_Position-Name_Platform>/04_HR沟通.md`
- Assessment preparation, when present: `05_笔试面试准备/<Track>/<Company_Position-Name_Platform>/笔试备考.md` and linked invitation/completion evidence
- Interview preparation/review: actual files in the role preparation directory and its dated `面试复盘/` folders; follow [Interview Review](interview-review.md) for confirmed-answer reuse

Use this structure:

```markdown
## 主投递记录与准备证据一致性检查

| 岗位 | 主投递记录状态 | 笔试／面试准备证据 | HR 沟通最新动作 | 是否一致 | 建议修正 |
|---|---|---|---|---|---|
```

Check:

- Whether the target opening state agrees with the dated interview evidence; the interview package must not maintain an independent current-status field.
- Whether any arrangements quoted in existing preparation evidence match the canonical record; readable answers need not repeat logistics.
- Whether actual review/interviewer notes contain a new result or decision missing from the canonical opening.
- Whether user-confirmed reusable revisions reached the relevant general preparation and confirmed personal facts reached the material bank; candidate answers stay with the current preparation/review. Keep process bookkeeping out of readable answers.
- Whether HR communication shows a newer action than the canonical state or dated history.

For review-only discrepancies, report inconsistencies and suggested fixes rather than inventing a resolution. When the user supplies clear new progress or an explicit correction, apply Automatic Local Recording in the same turn and verify the update; no repeated approval is needed.

## Similar Job Index Maintenance

Every scoped review should include a read-only maintenance check for the similar-job reference index when the report includes similar-job reference coverage.

Source pairing:

- Maintained index: `06_复盘与看板/相似岗位参考索引.md`
- Current application folders: `04_正式投递/*/*/`
- Historical application folders: `Legacy/01_历史岗位投递/*/`
- Reuse signals in job records: repeated references in `01_JD分析.md`, `02_简历修改建议.md`, `04_HR沟通.md`, interview packages, or recent double-days reports

Check:

- Whether a historical job is frequently used as a reference but is missing from the maintained index.
- Whether an indexed historical job path no longer exists, has been renamed, has been archived under a different path, or is too vague to resolve reliably.
- Whether a company with multiple role threads is represented too broadly in the index, causing one closed role to hide another active thread.

Use this structure:

```markdown
## 相似岗位索引维护建议

| 问题类型 | 岗位 / 索引项 | 证据 | 建议动作 | 是否需要用户确认 |
|---|---|---|---|---|
```

Rules:

- Output suggestions only. Do not edit `06_复盘与看板/相似岗位参考索引.md` unless the user explicitly confirms the change.
- Do not rename, move, archive, or delete folders during this check.
- If the index file is missing, report that it is missing and suggest creating it as a separate confirmed update.
- Prefer high-signal additions only: jobs with reusable JD analysis patterns, resume strategy, HR wording, risk patterns, interview preparation, or repeated use across multiple new jobs.
- For path problems, suggest the normalized current path and explain the evidence. Do not infer a path when multiple candidates are plausible.

## Review Output Guidance

Keep review output actionable:

- Highlight status changes and next actions.
- Separate facts from judgments.
- Flag conflicts instead of silently rewriting them.
- If a record is incomplete, list the missing field rather than inventing it.
- If the same company has multiple role threads, avoid treating a new thread as a closed old role unless the records explicitly say so.
- Separate Company Pool interest, concrete position records, and actual application state.
- If an ASu `/offer` dashboard is requested, generate it only from the reviewed unified state and label it as derived; do not edit it as a second ledger.

## Out of Scope Unless User Asks

Do not add or change these automation behaviors unless the user explicitly asks:

- External automatic HR follow-up messages. Require explicit permission for any recurring reminders.
- Automatic status count dashboards.
- Separate duplicate-detection automations; a configured daily audit already reconciles repeated actions within the same application.

These can be handled by a separate automation update if the user asks later.
