# Folder Structure

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

All paths are relative to the private workspace created by scripts/init.py.

`00_主控与策略/`

Reusable personal facts and evidence:

`01_事实与素材/`

Fixed resume versions:

`02_简历版本/`

Company records, canonical role mappings, opening status, and batch triage:

`03_候选池/`

Selected-job records:

`04_正式投递/<Track>/<Company_Position-Name_Platform>/`

Reusable written-test methods and selected mistakes:

`05_笔试面试准备/笔试备考/`

Company/role-specific assessment or interview preparation, created only when needed. Organizing user-supplied interview experiences, researching companies or collecting assessment banks can start before an invitation:

`05_笔试面试准备/<Track>/<Company_Position-Name_Platform>/`

For company/general research without a selected role, reuse the existing research location. Interview preparation separates `面经整理.md`, `公司研究.md` and `面试问答.md` by purpose; create only content-bearing files and preserve useful existing names/topic splits. Actual reviews use `面试复盘/<日期_轮次>/` for original Q&A and interviewer information, plus transcription/index when recorded. Follow [Interview Preparation](interview-preparation.md) and [Interview Review](interview-review.md). Assessment notes retain their existing layout. Confirmed reusable personal facts return to the material bank under the main skill.

Cross-job reviews and indexes:

`06_复盘与看板/`

Historical read-only reference:

`Legacy/`

Use `<Track>` = `秋招全职` or `日常实习`. Do not use Legacy as the default target for new work.

## Lead Versus Selected Job

A company lead, general referral, search result, or unselected JD does not automatically receive a local job folder. Handle sourcing and batch triage in conversation or the user-approved candidate system.

Create a local folder only when the user chooses to apply, engage with an HR contact, retain a concrete JD for tracking, or otherwise explicitly selects the role. Company-level interest and concrete-position tracking remain separate.

## Selected-Job Files

Once initialization is authorized, create or update the canonical record in `03_候选池/openings.json` and save necessary JD text. If the JD is already stored locally, point `body_path` to it instead of creating a duplicate.

Create additional files only when there is content to retain:

- `00_JD原文.md`: source JD and provenance when a local copy is needed.
- `01_JD分析.md`: analysis substantial enough to warrant a separate document.
- `02_简历修改建议.md`: a fixed-resume selection or material issue needing a separate explanation.
- `04_HR沟通.md`: actual communication or an explicitly requested draft worth retaining.
- `05_投递记录.md`: dated evidence/history needing a separate document; current state stays in the JSON record.
- `附件与截图/材料说明.md`: an inventory when actual attachment or screenshot material exists.

Brief analysis can stay in the canonical record's Notes. Preserve the original JD text. Do not create empty files for these headings or require every template for each job. Existing files remain in place and can continue to be updated; do not consolidate, move, or delete them automatically.

The sections below are optional templates, not a checklist of mandatory files. Do not create a company-specific resume artifact during initialization.

### `00_JD原文.md`

```markdown
# JD 原文

## 岗位基本信息

- 公司：
- 岗位：
- 来源平台：
- 岗位链接：
- 招聘类型：秋招全职 / 日常实习 / 其他
- 地点 / 远程：
- 到岗、出勤或毕业要求：
- 语言要求：
- 记录日期：

## JD 原文

<忠实保存原文；如只能概括，明确标注为摘要>

## 来源备注

- 信息来源：
- 获取时间：
- 页面是否需要重新核验：
- 缺失信息：
```

### `01_JD分析.md`

```markdown
# JD 分析

## 1. 岗位基本信息

- 公司：
- 岗位：
- 招聘类型：
- 地点 / 远程：
- 来源平台：

## 2. 海投判断

- A/B/C：
- 当前分类依据：
- 推荐动作：立即投 / 批量投递 / 待确认后投 / 暂缓 / 跳过
- 明确排除命中：否 / 是
- 硬门槛：
- 主要匹配点：
- 主要风险点：
- 待确认信息：

## 3. 固定简历路由

- 建议版本：BOSS 唯一线上版 / R1 泛运营 / R2 产品数据 / R3 金融业务
- 版本状态：读取版本索引，区分启用、文案确认、制品生成与待确认事项
- 核心职责与版本对应：
- 是否需要改简历：默认否

## 4. JD 关键词

- 岗位能力：
- 行业 / 业务：
- 工具 / 技能：
- 已被固定版本覆盖：
- 未被覆盖但不应硬写：
```

Do not put a full resume rewrite in `01_JD分析.md`.

### `02_简历修改建议.md`

The filename is retained for compatibility. Its normal purpose is now fixed-version selection, not per-company rewriting.

```markdown
# 简历版本选择与风险

## 1. 路由结果

- BOSS 在线简历：唯一完整版，不分 R1/R2/R3
- 附件方向：R1 泛运营 / R2 产品数据 / R3 金融业务
- 实际选择：
- 语言：中文 / 英文 / 待确认
- 版本状态：
- 实际读取文件：
- 最终发送或上传文件：
- 是否建议制作新版本：默认否

## 2. 覆盖判断

- 可直接覆盖的 JD 核心职责：
- 可以在 HR 沟通中补充但不改简历的内容：
- 固定版本未覆盖的要求：
- 是否构成投递阻塞：

## 3. 事实与表达风险

| 表述或要求 | 来源 | 风险等级 | 处理 |
|---|---|---|---|

## 4. 共享版本改进建议

- 是否值得修改共享 R1/R2/R3：否 / 是
- 是否影响多个目标岗位：
- 建议修改：
- 需要用户确认：

## 5. 版本使用记录

| 日期 | 场景 | 版本 / 文件 | 证据 | 备注 |
|---|---|---|---|---|
```

Rules:

- Do not copy an original and adjusted full resume into every job folder.
- Do not swap projects, reorder bullets, or insert JD keywords into a fixed master for routine applications.
- Record a shared-version proposal only when it benefits multiple target roles or the user explicitly requests a revision.
- Do not claim a file was sent or uploaded without visible evidence or user confirmation.

### `附件与截图/材料说明.md`

Create `附件与截图/` during selected-job initialization.

```markdown
# 附件与截图说明

记录日期：

## 文件清单

| 文件 | 类型 | 来源 / 日期 | 用途 | 隐私或公开边界 |
|---|---|---|---|---|

## 备注

- 已提交简历：
- 投递证明：
- 其他说明：
```

If no attachment exists, say so. Do not invent an upload or copy a resume artifact into the folder by default.

### `04_HR沟通.md`

```markdown
# HR 沟通

## 1. 待发送话术

## 2. 岗位相关亮点

-

## 3. 待确认回复口径

- 到岗：
- 出勤：
- 实习周期 / 全职毕业时间：
- 城市：
- 薪资：
- 语言：
- 作品 Links：

## 4. 实际沟通记录

| 日期 | 平台 | 对方原意 / 摘要 | 我的实际回复 | 状态变化 | 下一步 |
|---|---|---|---|---|---|
```

Keep proposed wording separate from messages actually sent.

### `05_投递记录.md`

Current status, next action, and follow-up date live only in `03_候选池/openings.json`. Link its stable ID from this file; keep dated evidence and historical transitions here.

```markdown
# 投递事件记录

- 岗位主记录：<openings.json 路径与 ID>
- 当前状态查询：读取该主记录，不在本文件另填当前值。

## 事件经过

| 日期 | 事件 | 当时状态变化 | 证据 | 当时采用的简历/附件 |
|---|---|---|---|---|

## 复盘

- 岗位吸引点：
- 风险点：
- 可复用经验：
```

ASu `/offer` output is a derived view of the canonical opening, never an editable ledger.

## Update Rules

- Preserve existing useful content and append dated events.
- Replace placeholders only when new information clearly fills them.
- If an update would overwrite non-placeholder content, show the exact target section before writing.
- Do not infer that a draft message was sent, a form was submitted, an attachment was uploaded, or an interview/offer occurred.
- Keep the exact submitted resume version and evidence when known.
- Do not silently create missing status, follow-up dates, application results, or personal facts.
