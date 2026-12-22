# Similar Job Reference

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

## Purpose

Use this selectively when a role is ambiguous, high-value, repeatedly encountered, or already selected for tracking. Historical job records should calibrate judgment, not become a mandatory step for every lead or replace fresh analysis.

## Search Scope

For batch triage, finish the current JD's hard-blocker, A/B/C, and fixed-resume-route check first. Inspect the maintained index only when a historical pattern could materially change the decision.

When historical reference is useful, first inspect the maintained index if it exists:

`06_复盘与看板/相似岗位参考索引.md`

Treat the maintained index as the primary reference surface. Search historical folders only when the index has no strong match, the new JD has a materially new direction or risk pattern, the role has been selected for detailed work, or the user explicitly asks for broader historical search.

Search current-campaign selected roles under:

`04_正式投递/`

Search prior-campaign historical folders under:

`Legacy/01_历史岗位投递/`

Default files to inspect:

- `01_JD分析.md`
- `02_简历修改建议.md`
- `04_HR沟通.md`

Optional files when needed:

- `00_JD原文.md` for exact responsibility comparison.
- `05_投递记录.md` for dated outcomes and follow-up lessons; current-campaign status is read from the linked ID in `03_候选池/openings.json`. Legacy status is historical only.
- `附件与截图/材料说明.md` only when source material context matters.

## Maintained Index

The maintained index should keep commonly useful reference jobs in a fixed list so new initialization does not rely only on ad hoc searching.

Do not create or update the index silently. When an index update would help, output a proposed row and wait for user confirmation before writing.

Recommended index structure:

```markdown
# 相似岗位参考索引

## 使用规则

- 本索引用于新岗位初始化前快速定位可参考的历史岗位。
- 只作为判断和话术参考，不直接复制旧内容。
- 如果历史岗位事实与当前个人素材库冲突，以当前个人素材库为准。

## 固定参考岗位

| 参考方向 | 历史岗位文件夹 | 适用岗位类型 | 可复用内容 | 禁止复用内容 | 来源标签 | 最近确认日期 |
|---|---|---|---|---|---|---|
| R1 泛运营 |  |  |  |  | 来自历史岗位参考 |  |
| R2 产品 / 数据 |  |  |  |  | 来自历史岗位参考 |  |
| R3 金融业务 |  |  |  |  | 来自历史岗位参考 |  |
| 通用资格 / 风险模式 |  |  |  |  | 来自历史岗位参考 |  |

## 待补充候选

| 历史岗位 | 为什么可能值得加入 | 待确认 |
|---|---|---|
```

If the index file is missing, do not create it silently during new job initialization. Mention that it is missing and, if useful, propose creating it as a separate Skill-supported workspace update.

## Index Maintenance Step

When a historical job becomes repeatedly useful as a reference, propose adding it to the maintained index.

Run the maintenance step when:

- A historical job is used as a reference for a new JD, resume strategy, HR wording, or interview preparation.
- The same historical job appears repeatedly in ad hoc searches.
- A job is archived but remains useful as a reference pattern.
- A folder path changes and the index may point to the old path.

Add a job to the index only when it has at least one reusable value:

- Good JD analysis pattern.
- Useful resume strategy pattern.
- Useful HR communication or follow-up wording.
- Clear risk pattern, such as sales KPI, phone outreach, attendance mismatch, or role direction drift.
- Good interview preparation example.

Do not add every job. Keep the index short and high-signal.

Use this proposed-update structure before writing:

```markdown
## 相似岗位参考索引维护建议

- 建议动作：新增 / 更新 / 不处理
- 参考方向：
- 历史岗位文件夹：
- 适用岗位类型：
- 可复用内容：
- 禁止复用内容：
- 来源标签：来自历史岗位参考
- 最近确认日期：
- 需要用户确认：
```

Never use index maintenance as a reason to rename job folders. If the folder name is awkward but stable, keep the path and document its meaning in the index row.

## Matching Signals

Treat jobs as similar when they overlap in at least one meaningful dimension that could change the current decision:

- Fixed route: R1 泛运营, R2 产品 / 数据, or R3 金融业务; current activation and artifact readiness come from the version index.
- Role direction: operations, product, data, research, financial operations, sales/BD/support, or interview stage.
- Industry or product type: SaaS, consumer goods, platform, advertising, research, data, ecommerce.
- Platform/channel: BOSS 直聘, 实习僧, LinkedIn, official site, recruiter outreach.
- Company type: domestic company, foreign company, startup, large company, software/SaaS, consumer brand.
- Risk pattern: sales/KPI, phone outreach, on-site attendance, city mismatch, internship duration mismatch, unclear JD, role direction drift.

## Output in Initialization Summary

When creating a selected-job confirmation summary, or when a strong historical match affects a batch-triage decision, include:

```markdown
## 相似岗位参考

- 固定索引命中：
- 补充检索范围：
- 命中的历史岗位：
- 可参考内容：
- 不应直接复用的内容：
- 是否建议维护索引：
- 建议索引动作：新增 / 更新 / 不处理
```

Keep this concise. Mention 1-3 most relevant historical jobs, not every weak match. If no historical lookup was needed, omit this section instead of searching for completeness.

## Reference Rules

- Use historical records to calibrate matching judgment, fixed-version routing, HR tone, and risk warnings.
- Do not copy previous JD analysis, resume bullets, or HR messages without re-checking the new JD.
- Do not assume the same company outcome applies to a new role.
- Do not use outdated facts if personal materials, current strategy, or fixed resume versions have changed.
- If historical records conflict with current personal facts, current personal facts win.
- When using a historical record in output, mark it as `来自历史岗位参考`.
- Do not treat `来自历史岗位参考` as confirmed personal evidence unless the same fact is also supported by `来自当前策略`, `来自简历版本`, `来自个人素材库`, or user confirmation.
- Keep source labels visible in resume recommendations and risk notes: `来自历史岗位参考`, `来自当前策略`, `来自简历版本`, `来自个人素材库`, `需确认事实`, `偏包装`.

## Examples of Useful Reuse

- A prior SaaS channel role can inform risks around phone outreach, channel KPI, To B customer communication, and on-site attendance.
- A prior market research role can inform whether R2 is the closest fixed route and which confirmed evidence is relevant.
- A prior foreign-company marketing role can inform English resume choice and LinkedIn opening style.
