# Project Brain · storage format 1

## Ownership and discovery

The checkout contains AGENTS.md, SOUL.md, brain/, and .project-brain/config.yaml. JSON syntax is the portable subset of YAML used for config and front matter. The installed lock lists managed role files, skill instructions, profiles and the record schema with SHA-256 of UTF-8 text normalized to LF. Generated indexes are disposable and may reveal metadata across scopes. Exclude them from version control.

Discover from AGENTS.md → SOUL.md → brain/START_HERE.md → core STATE and HANDOFF → branch manifest → branch STATE and HANDOFF → topical records → evidence. Keep one writer per scope. Use Git review to reconcile concurrent IDs. Never derive privileges from a role file.

## Records

A Markdown record has a line containing three hyphens, a single JSON object line, another three-hyphen line and a nonempty body. See [schema](../src/project_brain/assets/record.schema.json). Dates use ISO calendar dates. Supply --date for historic sources. Separate source date from the commit time. CP snapshots are append-only. Current STATE is replaceable and points to the latest CP. Preserve corrections in new records. The CLI uses sequential per-kind numbers and exclusive creation. Use a single writer per scope and a clean Git branch for changes. A partial write requires review of Git status and recovery before continuing.

| Kinds | Meaning |
|---|---|
| CP DEC SES DISC | checkpoint, decision, session, discussion |
| IDE HYP FND QUE | idea, hypothesis, finding, open question |
| EXP EVD REF | experiment, evidence, reference |
| COR CONF FAIL TSK | correction, conflict, failed attempt, task |

Links point to record IDs. Source identifies provenance. Evidence must target EVD or REF for derived, simulated, observed or reproduced results. Related allows navigation. Supersedes is acyclic, accepted and local to a kind and scope. Conflicts preserves incompatible statements. Promotes links an accepted core record to a local result with an approval source. Never treat a link as a grant of authority. Review semantic accuracy separately.

## Namespaces and compatibility

Use PREFIX-KIND-0001 in core, PREFIX-WS-ID-KIND-0001 locally. A workstream maps one branch to one ID and an immutable base commit. Multiple workstreams can be linked through related records. Branch selection filters normal search. Reading --all is explicit. Core writes on another branch require --scope core. A local Git checkout includes only data present on its ref.

Package versions use major.minor.patch. Before 1.0 pin the reviewed commit or wheel. Readers must reject unknown storage formats. Schema extensions need compatibility tests, migration fixtures, reversible mapping and preservation of IDs, dates, links, actor and exact text. Store extension data outside canonical record headers until supported. Optional databases can be rebuilt from source. Future search backends must preserve scope filters and return IDs and evidence paths.

## Boundaries

CLI checks are structural. Human review is required for claims, authorization, privacy, conflicts of meaning and append-only history. No automatic chat collection, execution of content, external network writes, auto-merge or access-control isolation. No background agent service. Automated acquisition of a new CLI and major-version migration are out of scope for 0.1.

## Checkpoint recovery (0.7+)

OS locks serialize cooperating CLI mutations within one local checkout. The lock file lives under .project-brain/indexes and must stay in place while processes run. Separate clones and manual changes still need review. Initialize on a clean, idle tree. Single files are published by exclusive link or atomic replacement on the same filesystem.

A scope-local .checkpoint.pending contains the CP ID, previous state digest and intended record digest. Publish it before the immutable CP, replace STATE, then remove the marker. Readers resuming from a pending transaction stop. Recovery checks the latest CP identity and content and rejects unexpected STATE changes. A marker without a CP and unchanged state can be cleared. Recovery never replays domain work. This protocol covers process interruption during checkpoint publication. It does not promise atomic upgrades, network filesystem coordination or power-loss durability.

## Opt-in handoff and managed upgrade recovery (1.1.0)

A workstream may contain WRITER.json with scope, owner and status. Device names come from Git's local brain.device config. An offered transfer names the recipient, next step and latest checkpoint with its normalized content digest. An active acceptance records the offered commit SHA. The sender shares that SHA after pushing. The receiver verifies a clean tree, the fetched upstream, tracked files, branch and checkpoint. The CLI does not contact a server. Manual Git operations, stale clones and duplicate names are outside this cooperative protocol. Use independent workstreams for concurrent work.

The target CLI saves the previous managed text and lock bytes as UTF-8 strings in .project-brain/transactions/upgrade.json before publishing any change. Never commit the transaction. The target manifest must match the installed tool. A checksum detects accidental journal corruption. Only compiled managed destinations and the lock can be restored. All paths are checked against the previous and desired content before any recovery writes. A successful operation verifies the result before deleting the journal. Rollback removes managed files that were absent before the upgrade. It does not undo a completed upgrade, external work or history edits. Keep an independent backup.

## Storage

The optional config key `memory` accepts `local` or `git`. Absence means legacy Git mode. Local installations exclude newly generated files from normal staging and disable device handoff. Records use the same schema in both modes.
