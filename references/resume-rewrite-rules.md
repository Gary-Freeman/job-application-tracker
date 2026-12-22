# Resume Routing and Rewrite Rules

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

## Purpose

Routine autumn-recruiting work selects a fixed broad resume. It does not create a new company-specific resume, swap projects for each JD, or rewrite every bullet to mirror JD keywords.

Only revise resume wording when:

- building or materially revising a shared broad version;
- activating a direction that the current version index still marks inactive;
- correcting a factual conflict across shared sources;
- the user explicitly requests a wording change;
- a repeated, high-value gap affects many target roles and merits a shared-version update.

## Current Sources

Use the task-specific entry points in `SKILL.md`. For ordinary routing, read the route entry, version index, and relevant `03_候选池/roles.json` record/alias/hard gates. For wording changes, read only the exact BOSS or R1/R2 Markdown and the affected fact/Claim evidence. Expand for a specific conflict, not by preloading every fact file.

Legacy brand/marketing, market/user-research, and data-analysis masters under `Legacy/00_旧个人素材库/简历母版/` are evidence and layout sources only. They are not the current routing system and must not cause new per-role resume branches.

## Artifact Model

### BOSS online resume

- Exactly one complete Markdown source.
- It does not carry an R1/R2/R3 label.
- It retains a broad, fact-checked view of useful experience.
- Switching between full-time and internship changes the relevant platform fields, not the whole body by default.
- Do not edit the live BOSS page without a separate explicit request and a fresh read of the live page.

### R1 fixed attachment

- Direction: 泛运营.
- Covers operations, product operations, commercial/strategy operations, market/content/ecommerce operations, and business-support roles.
- Uses the current strategy and mapping files for its stable content.

### R2 fixed attachment

- Direction: 产品/数据.
- Covers product support, business/data analysis, user or market research, project/requirements work, UAT/business testing, and data-enabled operations.
- Uses the current strategy and mapping files for its stable content.

### R3 fixed attachment

- Direction: 金融业务.
- Read activation and artifact readiness from the current version index; do not restore historical frozen labels.
- Do not claim that an R3 resume exists or is ready merely because `02_职位到简历版本映射.md` contains the route.
- When a worthwhile role maps to R3, inspect the current artifact and claim status. Raise only actual remaining gaps; do not repeatedly ask to activate a direction already activated by the user.

Chinese and English are language variants of the same direction, not additional directions.

## Routine JD Routing

For each JD, follow the current project mapping's decision order: eligibility/location → actual responsibilities → user intent/preparation cost → fixed version and language. Use `roles.json` for classification and exact alias overrides. Company industry alone cannot route an ordinary product/data/operations role to R3; a material-readiness gap is not an eligibility denial. Record the actual version only when known, and keep routine handling free of per-JD rewriting.

Default output is a route, not a rewrite:

```markdown
## 简历路由

- A/B/C：
- 建议动作：立即投 / 批量投递 / 待确认后投 / 暂缓 / 跳过
- 固定版本：BOSS 唯一线上版 / R1 泛运营 / R2 产品数据 / R3 金融业务
- 版本状态：读取版本索引，区分启用、文案确认、制品生成与待确认事项
- 选择依据：
- 可覆盖的核心职责：
- 不能覆盖或需确认的要求：
- 是否需要改简历：默认否
```

Do not use “修改后投” as a reflex. Use it only when a real blocker can be resolved by a shared-version correction or confirmed missing fact.

## Broad-Version Revision

When a shared version genuinely needs work:

1. Identify the affected direction and whether the change benefits multiple target roles.
2. Read the exact current Markdown source and relevant personal facts.
3. Use ASu `/asu` only as a candidate-drafting layer when useful.
4. Compare every proposed strong claim with evidence, personal scope, delivery stage, and result type.
5. Show the proposed shared change and affected versions before writing.
6. Complete the authorized Markdown/artifact scope and record affected surfaces in the version index sync section. Keep external platform changes separate and label pending copies/artifacts explicitly. Retain dated artifact revisions with `_已发布版本/`; no file hashes.

Preserve high-value evidence such as scale, methods, tools, deliverables, constraints, and results. Do not weaken a distinctive fact merely to insert a JD keyword.

## Source Labels

Use visible labels whenever provenance or confidence could be confused:

- `来自当前策略`: current direction, category, or mapping file.
- `来自简历版本`: wording already present in a reviewed broad resume.
- `来自个人素材库`: fact supported by the material bank or fact checklist.
- `来自历史岗位参考`: reusable pattern only; not personal evidence.
- `来自ASu候选草稿`: draft wording that still needs local validation.
- `需确认事实`: missing metric, timeframe, ownership, scope, tool, deliverable, or result.
- `偏包装`: rhetorically stronger than evidence supports.

Classify proposed outward-facing wording:

- `安全改写`: directly supported by current evidence; wording/emphasis changes only.
- `需确认事实`: potentially usable only after the missing fact is confirmed.
- `偏包装`: discussion candidate; do not use externally without explicit acceptance and defensibility.

ASu's “confirmed” label is not sufficient by itself. A claim becomes locally safe only when it matches current evidence and user-confirmed scope. ASu pending maps to `需确认事实`; expired/rejected/not-adopted claims stay out.

## `02_简历修改建议.md`

Keep this filename for compatibility, but use it primarily as a fixed-version routing record:

- selected fixed version and exact file path;
- readiness and language;
- why it covers the JD;
- material gaps and risk boundaries;
- the exact submitted/uploaded version once evidence exists;
- a shared-version change proposal only when one is genuinely warranted.

Do not paste a full original-versus-adjusted resume into every job folder. If the user explicitly requests a one-off wording discussion, label it as a non-authoritative draft and do not create a new attachment automatically.

## Resume Artifact Boundary

Default behavior is Markdown-only. Do not create, edit, copy, export, convert, render, or overwrite `.docx`, `.pdf`, or final resume `.html` files merely because a JD or reference resume was provided.

Phrases such as `作为原型`, `参考这个简历`, `按这个简历改`, or `从已有简历里找去修改` authorize reading for structure and wording, not file creation.

Before artifact work, show:

- approved source Markdown or resume file;
- target output path and name;
- whether the source will be copied or overwritten;
- whether HTML and/or PDF is required;
- whether ASu `/make-resume` or `/asu-resume` will be used;
- print-preview or layout QA plan.

Use `/asu-resume` only when the user explicitly requests the ASu layout. Otherwise `/make-resume` can create an editable HTML/PDF artifact after authorization. Never write generated artifacts into the ASu plugin cache.

## Hard Boundaries

Do not write the user as having unsupported:

- campaign execution, media buying, budget ownership, account growth, or sales results;
- production data platforms, advanced modeling, production-grade engineering, A/B tests, or metric ownership;
- loan decisions, securities trading, accounting, audit, legal/compliance review, or settlement responsibility;
- enterprise consulting delivery, company adoption, manager praise, or business outcomes;
- ownership of team, vendor, platform, or AI-produced work.

Keep course/research projects clearly identified. Preserve the confirmed public name, dates, responsibility boundaries, de-sensitized metrics, product-publicity limits, and evidence gaps from the current fact files.
