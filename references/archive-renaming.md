# Archive and Rename Rules

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

## Purpose

Use this when the user asks to rename, archive, migrate, normalize, or clean up historical job folders.

The goal is to preserve traceability and avoid folder moves appearing in Git as accidental delete-old/create-new churn, especially for historical folders such as `历史_Amazon` or `历史_MPS`.

## Default Archive Method

Prefer status-only archival in the canonical opening instead of renaming folders.

Archive priority:

1. Update the target ID in `03_候选池/openings.json` using evidence; append a dated archive event if useful.
2. Mark reusable value in the similar-job reference index when the job remains useful as a reference.
3. Rename one explicit folder only when status/index marking is insufficient and the user confirms the path change.
4. Do not batch-migrate individual job folders during ordinary archive work.

## User-Authorized Campaign Migration

The ordinary rules above do not prevent a one-time workspace migration when the user explicitly asks to archive an entire prior recruiting campaign and start a new structure.

Before migrating:

- inventory the current active sources and the prior-campaign directories;
- verify that the destination does not exist;
- state the old-to-new path manifest and explain which records are treated as legacy;
- preserve every file and its internal status without converting stale records into rejection, closure, or another inferred outcome.

During migration:

- move each reviewed top-level source or active file to one explicit destination;
- do not delete and recreate content;
- keep Legacy material read-only by default;
- do not mix old per-JD resume artifacts into the new fixed-version folders.

After migration:

- create an archive note containing the date, scope, and path map;
- update the active workspace instructions and every Skill path reference;
- compare file counts and inspect Git status;
- search for stale active-path references and report any intentionally retained historical references.

Update or propose updates to:

- `04_正式投递/<Track>/<job>/05_投递记录.md`
- `04_正式投递/<Track>/<job>/04_HR沟通.md` when the archive reason comes from communication
- `06_复盘与看板/投递复盘.md` when a cross-job summary is needed

Recommended dated archive event in `05_投递记录.md` (current status, next action, and follow-up date live only in `openings.json`):

```markdown
- 岗位主记录 ID：
- 事件日期：
- 归档决定与证据：
- 保留参考的原因：
```

## Rename Only When Needed

Only rename a job folder when the user explicitly wants a path change or the current folder name is materially misleading.

Do not infer permission to rename from phrases like `归档`, `整理历史岗位`, `历史岗位清理`, or `放到历史里`. Treat these as status-only archival unless the user explicitly asks to change the folder path.

Before renaming, show:

- Current path.
- Target path.
- Why status-only archival is insufficient.
- Whether the target path already exists.
- Which files will move.
- Expected Git impact.
- Whether the similar-job reference index points to the old folder.
- Which interview package or review-output links may be affected.

Wait for user confirmation before performing the rename.

## Git-Safe Rename Rules

- For ordinary job-folder renames, rename one explicit job folder at a time. For an explicitly authorized campaign migration, move only the reviewed top-level paths in the migration manifest.
- Prefer `git mv <old-path> <new-path>` when the workspace is a Git repository and both paths are tracked.
- If `git mv` is not appropriate, use one explicit `mv` for one folder and then inspect `git status`.
- Do not batch move historical folders.
- Do not use delete/recreate workflows.
- Do not use `rm -rf`, recursive delete commands, or bulk deletion.
- After a rename, inspect Git status and report whether Git recognizes the change as rename or delete/add.
- If Git reports delete/add instead of rename, stop and report the status; do not try corrective delete/recreate commands.

## Historical Folder Naming Guidance

Avoid vague prefixes like:

- `历史_Amazon`
- `历史_MPS`
- `历史_字节`
- `历史_外企`

Prefer keeping the original stable job folder name and recording archival status in the canonical opening and dated evidence in Markdown.

If a historical prefix is truly needed, use the full job identity:

`历史_<Company>_<Position-Name>_<Platform>`

But do this only after confirmation, because path changes can affect links from interview packages, double-days automation process outputs, and similar-job references.

## Link and Reference Updates

If a folder is renamed, check and propose updates to references in:

- `05_笔试面试准备/<Track>/<job>/00_面试信息.md`
- `05_笔试面试准备/<Track>/<job>/05_面试复盘.md`
- `06_复盘与看板/*.md`
- similar-job reference index if it points to the old folder

Do not update these references silently during review. List proposed edits and wait for confirmation when the rename touches multiple files.

## Similar-Job Index Interaction

When archiving a job that has reusable value, propose an index update instead of changing the folder name.

Use this structure:

```markdown
## 相似岗位参考索引建议

- 是否建议加入 / 更新索引：是 / 否
- 原岗位文件夹：
- 建议参考方向：
- 可复用内容：
- 不应复用内容：
- 归档状态：
- 是否需要用户确认：
```

If a renamed folder is already listed in the similar-job reference index, propose the old-path to new-path update after the rename plan is confirmed.
