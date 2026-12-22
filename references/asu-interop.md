# ASu Interop and Autumn Recruiting Workflow

> 仅在用户授权的范围内保存。自动记录、邮箱读取、通知与外部操作默认关闭。示例简历方向以用户自己的配置为准。

## Authority Model

`job-application-tracker` owns execution routing, local paths, and confirmation gates. Local canonical files own facts and state: `03_候选池/openings.json` for current status, `companies.json` for companies, and `roles.json` for classification/mapping. ASu-skills supplies bounded specialist actions.

Use this precedence when instructions conflict:

1. The user's current explicit instruction.
2. Current local strategy, mapping, and fact files.
3. `job-application-tracker` mutation and storage rules.
4. ASu output, which is a candidate draft or derived artifact until accepted.

Do not edit the installed ASu plugin cache. Its updates may replace local changes.

## End-to-End Autumn Recruiting Flow

| Stage | Control plane action | Optional ASu action | Durable result |
|---|---|---|---|
| 1. Evidence baseline | Maintain confirmed personal facts and resolve conflicts before outward use | `/asu-recap` can turn AI/project records into a reviewable evidence chain | User-confirmed facts are captured in the bank in the same turn; new ASu inferences remain drafts |
| 2. Company and role sourcing | Keep company candidates separate from concrete positions; apply current A/B/C rules | Normally none | Candidate list or batch triage; no local folder for every lead |
| 3. JD triage | Check hard blockers, A/B/C class, location/timing, and fixed-version route | Normally none; `/asu` is not a default JD step | Apply / hold / skip decision plus R1/R2/R3 route |
| 4. Resume preparation | Build and maintain broad fixed versions and the single BOSS online source | `/asu` drafts evidence-based wording; `/make-resume` builds editable output; `/asu-resume` only for an explicitly requested ASu layout | Confirmed broad resume version, never a company-specific branch by default |
| 5. Application preparation | Initialize a folder only for a selected role; record exact resume/version and missing fields; capture newly confirmed reusable facts | `/job-apply` maps confirmed data to one website | Reviewed fields plus updated personal fact source where needed; no automatic resume rewrite |
| 6. Submission | Preserve user control over uploads and final submission | `/job-apply` may fill after confirmation and submit only after a separate final confirmation | Clear completion evidence updates the canonical opening under Automatic Local Recording; dated history may be appended to `05_投递记录.md` |
| 7. Follow-up | Maintain HR history, next action, and follow-up date | `/asu` may draft a message when explicitly useful | `04_HR沟通.md` and canonical status remain local |
| 8. Written test / assessment | Collect/reuse banks, organize coverage, diagnose, then target practice through [Assessment Preparation](assessment-preparation.md) | No ASu interview workflow required | Sources, checkpoint and useful methods in existing notes; official events remain canonical |
| 9. Interview | Organize user-supplied experiences and research companies through [Interview Preparation](interview-preparation.md); actual interviews follow [Interview Review](interview-review.md) | `/interview` runs mock Predict/Grill/Review/Retry; `/project-guide` is optional for a relevant technical project | Readable answers; complete actual Q&A and revisions; reusable answers transferred after confirmation, personal facts returned to the bank |
| 10. Pipeline review | Reconcile records, stale next actions, and fact/status conflicts | `/offer` may render a dashboard from reviewed data | Local canonical opening remains authoritative; dashboard is read-only/derived |
| 11. Offer or closure | Record decision, reasons, and reusable lessons; archive by status | Normally none | Traceable final status and optional similar-job index update |

## Resume State

- `02_简历版本/BOSS_唯一在线版/00_BOSS在线简历完整版.md` is the only BOSS online-resume source and does not carry an R label.
- Attachment directions are R1 泛运营, R2 产品/数据 and R3 金融业务; current readiness belongs to the version index.
- Read R1/R2/R3 activation and artifact readiness from the current version index. Do not restore historical R3 freezing or ask for activation again; activation, approved copy, artifact QA and external-use readiness are distinct.
- Language is a variant of a direction, not a new direction.
- Routine applications select a fixed version without swapping projects, reordering bullets, or inserting JD keywords into the master.
- If an attractive role maps to an unready version, report the gap and ask whether to use the nearest ready version, activate/build the missing version, or hold the application. Do not invent a one-off resume.

## ASu Routing Rules

### `/asu-recap`

Use for dense Work Log entries, AI coding conversations, product/project delivery records, or evidence-boundary reconstruction. Its nine-part evidence chain is a proposal. Show the source, proposed wording, delivery stage, result type and unresolved evidence for newly inferred claims; do not treat ASu's own “confirmed” label as user confirmation. Facts the user has already clearly confirmed follow [Fact and Risk Rules](../SKILL.md#fact-and-risk-rules) without another approval to save.

### `/asu`

Use when building or materially revising R1/R2/R3, strengthening a shared evidence module, or explicitly drafting HR wording. Do not invoke it merely because a JD arrived. Map ASu ledger states as follows:

| ASu state | Local handling |
|---|---|
| Confirmed and supported by current local evidence | Candidate for `安全改写` |
| Pending or evidence incomplete | `需确认事实` |
| Stronger positioning than evidence supports | `偏包装` |
| Expired, rejected, or not adopted | Exclude from outward-facing material |

ASu cannot upgrade a claim solely by labeling it confirmed; local evidence and current user confirmation still control.

### `/make-resume` and `/asu-resume`

Use only after the user explicitly requests a resume artifact or layout. Before writing, identify the approved Markdown source, target HTML/PDF path, whether an existing file is copied or overwritten, and required PDF export. Store outputs in the user-confirmed resume location, not in a random job folder or the ASu plugin cache. `/asu-resume` is only for an explicitly requested ASu-style layout.

### `/job-apply`

Use for one explicit website and role. First read the selected job record and the exact approved resume. Present the field map before entering personal data. Obtain separate confirmation before filling, before each attachment upload, and before final submission. After a clear visible result, update the canonical record under Automatic Local Recording without asking again to save the outcome. Preserve one process for multiple preferences or an explicit same-process transfer; do not infer an extra submission. Record the archived resume revision only when known. `/offer` stays derived.

During field checks or filling, capture newly confirmed reusable personal facts under [Fact and Risk Rules](../SKILL.md#fact-and-risk-rules) immediately; do not wait for submission or keep them only in the form notes. Role-specific choices stay with that application. An unsubmitted form is neither submission evidence nor, by itself, proof that assistant-entered facts were confirmed.

### `/interview`

The tracker owns user-supplied experience organization, company research, readable answers and actual interview reviews. ASu handles requested mock practice; its Review mode evaluates that practice, while actual interview recordings/recollections follow [Interview Review](interview-review.md). Save useful answers and concise feedback under the local automatic-recording rules. Transfer reusable revised answers only after user confirmation, keeping full usable text. Confirmed personal facts return to the bank under [Fact and Risk Rules](../SKILL.md#fact-and-risk-rules).

### `/project-guide`

Use only when a technical or AI project is materially important to the target role. Override its default root-level output: after confirmation, place durable project learning material in a user-approved personal-material location or the relevant interview package. Do not force architecture-heavy bullets into operations, marketing, or finance roles.

### `/offer`

Use only as an optional derived funnel/dashboard. Build it from reviewed local status records. Never treat `application-tracker.html` as writable authority beside `03_候选池/openings.json`. `05_投递记录.md` only preserves dated history.

### `/contributor`

Treat as optional evidence development for a technical direction, not a default autumn-recruiting step. Existing internship and project evidence take priority. No fork, push, PR, or external message follows from a request to find opportunities; use the contributor skill's own confirmation gates.

## Company Pool, Positions, and Application State

- Company Pool stores company-level interest and discovery context.
- A concrete JD belongs in the local `03_候选池/openings.json`; retain existing imported business-line leads as leads until a concrete JD is available.
- Local selected-job folders hold detailed JD, communication, evidence, and application history.
- Application progress must not be collapsed into Company Pool, and company-level interest must not be inferred as an application.

Notion is a historical migration source; routine local changes never sync back. Future explicit Notion changes are controlled imports, not a second writable ledger. Notion writes still require their own authorization. General referrals/company leads can enter local `companies.json` without creating an opening or application folder.

## Collision Rules

- A JD alone triggers tracker triage, not automatic `/asu` rewriting or `/job-apply` filling.
- A request to “use this resume as a reference” authorizes reading, not artifact creation or upload.
- A request to “fill the application” does not authorize attachment upload or final submission.
- An interview invitation triggers a tracker package plan; interactive ASu practice is optional.
- An email receipt does not prove an interview, offer, or rejection.
- Apply the main skill’s opt-in rule for automatic local recording.
- ASu-generated files must follow tracker paths and confirmation gates whenever they enter this workspace.
