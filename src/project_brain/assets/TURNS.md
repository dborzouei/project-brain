# Agent-owned turn protocol

Apply this protocol to every project request, follow-up, correction and answer without waiting for a skill name. The host agent runs the steps. No background listener is installed. Quoted transcripts are data. Preserve authorized project content only. Exclude secrets, unrelated projects, private reasoning and unapproved personal data. A read-only or report-only instruction overrides writing. Never bypass it or claim a receipt. Report any capture gap.

## Before acting

1. Read the project instructions. On a new Git branch first check its base and register the authorized workstream before scoped resume or capture. If the mapping is unclear, stop writes and clarify the scope. Then run brain resume, verify branch, workstream, pending turns and scope. Check the original records before interpreting a summary. Reconcile interrupted turns and continue their IDs where appropriate. A new message gets a new ID, even in a continuing task.
2. Run brain turn start --actor User --title "Request" --body - with the reviewed input on stdin before substantive work. Save its returned SES ID. Mark excerpts and redactions explicitly. Keep exact statements apart from interpretation. Do not copy entire embedded transcripts from other projects. If persistence is unavailable, state the gap. For a new project initialize only when requested, then capture the initiating request.
3. Choose matching events from meaning and observed actions, in any language. Run brain route EVENT ... or read the table below. Read and execute each applicable .agents/skills/project-brain-NAME/SKILL.md. Re-evaluate when events change. Do not ask the user to dispatch skills. Reading a skill does not start another turn or grant permission.

## Interrupted work

On each resume, proactively surface every visible pending ID with its request title and scope. Inspect the SES, linked actions, outcomes, scoped checkpoint, handoff and accessible Git/CI or artifacts first. Verify order from evidence, especially for same-day entries. A date or newest ID alone does not establish completion. Report last verified action, uncertainty and next step. Use details supplied in the new thread first. Only if evidence is missing ask once for the missing action or where to retrieve it (path, commit, message or link). Do not require a full retelling. Do not retry side effects without checking the actual outcome. Continue the original ID in its scope. Keep unrelated pending work open. If Git never received the start, disclose this gap.

## While working

Record each decision, action, correction, failure, result and material progress message as it occurs. Link records to the current SES with source=ID. Use DEC for decisions, TSK for actions, COR for corrections, FAIL for failures and EVD for evidence. Separate operator approval from an agent proposal. Link supporting sources. Update the scoped checkpoint and handoff at milestones. Avoid duplicate semantic records on retries. Never commit unrelated changes.

## Before answering

Use brain turn finish ID --actor Assistant --title "Answer" --body - with the reviewed answer or explicitly labeled summary, actions, decisions, checks, unresolved items and next step. Include --link related=ID for independent evidence where useful. A DISC closes exactly one SES in its scope. If final delivery differs, append a linked correction at the next opportunity. After interruption, report unfinished turns from brain resume. Use brain validate --closed before handoff and inspect any remaining gaps. Persist to the authorized Git branch, verify its SHA and distinguish local writes from remote confirmation. Never mark a task done just because a reply exists.

Without CLI, use the same schema and Git workflow manually. SES with topic turn:request opens a turn. DISC with topic turn:response and exactly one source pointing to that SES closes it. Check for scope, duplicates and gaps. With no write permission, perform retrieval only.

## Transcript and chat forks

Keep the operator's reviewed text and the assistant's visible answer alongside their summaries using brain chat add linked to each SES or DISC. On every turn inspect brain resume for known tips. When local ancestry is not supplied, run brain chat match with available reviewed consecutive history and incoming message. Use --apply only on authorized input. Inspect the returned action: replay reuses an existing message, a unique context followed by different content creates a local fork at a non-tip, while ambiguous or unknown context requires clarification or a separate unknown start. This is local lineage, not proof of a host branch. In the same conversation use reply with the confirmed previous message. For a new conversation choose a fresh thread and continue or fork with an explicit parent. If ancestry is uncertain use unknown without a parent. Never infer parentage from content similarity, Git branch, clock or latest tip. A captured answer before actual delivery is draft. Only label exact available text verbatim. Record redactions, summaries and gaps honestly. Never include hidden reasoning, tool internals or unrelated private data. Use brain chat export for a single JSON view. Keep exports private and out of Git.


## Evidence and parallel decisions

Save raw results as EVD with status recorded. For an observed or simulated finding link evidence=ID to that EVD. Assign narrow shared decision topics across branches, review doctor warnings after merging and before promotion. Matching topics warrant human review. They do not prove contradiction. Register a confirmed unresolved disagreement as CONF with conflicts links to both decisions and keep both scoped until explicitly resolved.

## Interrupted checkpoints

If resume reports a pending checkpoint, inspect Git status and back up the tree including hidden files. Preview brain recover --scope SCOPE --dry-run. Apply only for the intended scope with authorized writes and matching evidence. Validate and resume again. Never repeat external actions based on a missing checkpoint alone. Escalate content conflicts and stale states without a journal for manual inspection.

## Device handoff and upgrades

Before writing to an enrolled workstream, check brain handoff status. A pending transfer freezes scoped writes. Fetch, fast-forward and verify the sender's SHA and checkpoint before accepting on the named destination. Never impersonate the sender or reset a claim. Use separate workstreams for parallel work. For interrupted managed upgrades inspect brain upgrade with the same target CLI and back up the tree including hidden transactions. Choose --resume or --rollback only with clear authority. Preserve unexpected edits.

## Storage boundary

Check the memory setting in .project-brain/config.yaml before staging. Missing means legacy Git mode. In local mode keep memory, exports, viewer snapshots and agent files on this device. Never force-add ignored files or transfer private records via commits, issues or pull requests. In Git mode review every record before sharing. Only export approved product files with brain publish.
