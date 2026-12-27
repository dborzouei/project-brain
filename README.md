# <img src="docs/logo.svg" width="42" alt=""> Project Brain

[Explore the demo](https://dborzouei.github.io/project-brain/) · [Download v1.2.0](https://github.com/dborzouei/project-brain/releases/tag/v1.2.0)

**Project memory for coding agents and the people who work with them.**

> “Didn’t we already try caching this?”

You remember the test. You even remember which teammate ran it. What you can’t remember is why everyone agreed to drop the idea. It’s probably in a chat from three Fridays ago.

Project Brain keeps that answer next to your code. It’s a small Python CLI that saves decisions, experiments and unfinished work as readable files. Keep them on your machine or share them through Git. A new agent can pick up the thread even if you’ve switched tools.

[Quickstart](#quickstart) · [Try a handoff](#try-a-handoff-in-five-minutes) · [How it works](#how-it-works) · [Documentation](#documentation)

![Two branches of a search experiment, one testing an index and the other a cache](docs/images/branches.png)

In this demo, the cache looked fine until someone edited a note. The next search returned the old text. Now the team has a much better question to ask. **How do we know when a cached result is still valid?**

## Quickstart

The distribution name is `project-brain-memory`. The command is `brain`. The similarly named PyPI package `project-brain-cli` belongs to a different project. Use a fresh virtual environment for this release.

You'll need **Python 3.10 or later** and **Git** for branch workflows. The CLI has no third-party runtime dependencies. Once installed, it runs offline without a model account, API key, or database.

Clone the repository and install from the checkout in a virtual environment.

```sh
git clone https://github.com/dborzouei/project-brain.git
cd project-brain
python -m pip install .
brain --version
```

For a standalone installation with uv, run `uv tool install .` at the root of a checkout of this repository.

### See the viewer first

Try the demo from any directory. You can explore the graph before you create any records.

```sh
brain viewer --demo
```

Click **Keep the index for now**, then **Pin first path**. Select **Check the version first** on the other branch and click **Compare paths**.

![The comparison shows the last shared message and what each experiment uncovered](docs/images/compare.png)

The two paths start with the same question. Below it you can follow the tests, see which assumption changed and find the decision that replaced it. Click a record to read the original note.

The demo uses fictional data and runs offline. Press `/` to search. On a headless machine, save a copy with `brain viewer --demo --no-open --output demo.html`.

### Add Project Brain to your repository

Start on the primary branch of a clean repository. Run `init` once. Choose a short uppercase prefix you'll recognize in record IDs.

```sh
brain init --name Orchard --prefix ORC --memory local
brain profile add software
brain doctor
```

**Choose who can read the records.** Local mode adds the generated paths to `.gitignore`. The next session on this device can pick up where you left off. Another clone won't have the records. Keep a separate backup.

For shared history, use `--memory git` instead when creating the project. Review files before committing and pushing them. The installer asks when you omit the option in a terminal. Pressing Enter or running unattended selects local mode. Existing installations without the setting keep Git behavior.

If you already have an `AGENTS.md` or `SOUL.md`, the installer preserves it. Make sure your agent's instructions point to `.project-brain/TURNS.md`. Keep `.project-brain/indexes/` out of Git.

To start a new session, give your agent access to the checkout and ask it to do something specific.

> Read AGENTS.md and brain/START_HERE.md. What was the last verified result on this branch? Which questions are still open? Show me the records you used and check Git before repeating any work.

## Try a handoff in five minutes

A CSV import times out. Should the worker retry? Before writing the retry loop, leave the question and one observation for the next person. Run these commands in the Orchard project you just created.

### 1. Leave a question open

```sh
brain turn start --actor Sam --title "Retry failed imports" \
  --body "Can we retry an import safely if the worker times out?"

brain record FND --actor Lee --title "A timeout can happen after the write" \
  --body "The test worker saved the rows, then timed out before acknowledging the job." \
  --link source=ORC-SES-0001
```

### 2. Come back in a new session

Open a new terminal in the same checkout.

```sh
brain resume
brain show ORC-FND-0001
```

The first command lists the pending request and its linked finding. The second shows the full test observation. At this point, a new agent has enough context to explain why an unconditional retry could duplicate rows.

### 3. Record a proposal and the next test

```sh
brain record DEC --actor Lee --status proposed --title "Use an import ID" \
  --body "Check for an existing import ID before writing any rows." \
  --link source=ORC-FND-0001

brain turn finish ORC-SES-0001 --actor Lee --title "Retries need a guard" \
  --body "A timeout can follow a successful write. The import ID proposal needs review." \
  --link related=ORC-DEC-0001

brain checkpoint create --actor Lee --title "Retry investigation complete" \
  --body "Next, test two workers receiving the same import ID." \
  --link related=ORC-DEC-0001

brain validate --closed
brain resume
```

The request now has an answer. The design is still a proposal. Closing the conversation doesn't approve the change.

The IDs above assume an empty project. Use the IDs your CLI prints. For a handoff between machines, choose Git mode during setup and review the records before pushing.

## How it works

The starting point stays small. A session reads the current state and handoff, then follows links to the records it needs. Older records stay available for anyone who wants to check the reasoning.

| Question | Where to look |
| --- | --- |
| What should an agent read first? | `AGENTS.md`, `SOUL.md`, and `brain/START_HERE.md` |
| Where did the work stop? | `brain resume` and the current checkpoint |
| What evidence supports a decision? | `brain show ID` for the record, sources, and incoming references |
| Has another branch tried this? | `brain search "import ID" --all` across the histories available in this checkout |
| What still needs attention? | `brain doctor` for unfinished requests, open issues, and decisions that may need review |

### Keep experiments separate

A workstream gives a branch its own records, checkpoints, and handoff notes. With at least one code commit on `main`, try a new approach on a separate branch.

```sh
git switch -c experiment/import-retries
brain workstream WS-0001 --base main
brain resume
```

The agent sees shared project records and the current workstream. An unfamiliar branch requires an explicit scope or a new mapping. Merging code preserves the workstream's history. Promoting a local decision to a project-wide rule takes a separate review.

### Follow a conversation across forks

Conversation branches are independent of Git branches. Use `brain chat add` to save a reviewed message and `brain chat match` to compare supplied context against recorded message chains. Uncertain matches are flagged for review. A saved draft alone can't establish that a reply was delivered.

Run `brain viewer` to explore your history, or `brain chat export --all` for a single JSON view of the archived threads. The source files remain readable without the CLI.

### Hand work to another device

In Git mode, on a registered workstream, give each checkout a unique name using `git config --local brain.device desk`, replacing `desk` on the second device. The first device runs `brain handoff claim`. When the sender offers a transfer, scoped writes pause until the recipient verifies the pushed commit and checkpoint and accepts the handoff.

This is a cooperative workflow for synchronized checkouts. Two offline copies can't see each other's edits. Use separate workstreams for parallel work.

### Recover from an interruption

| What stopped? | Inspect first | Next step |
| --- | --- | --- |
| A chat session | `brain resume` | Check the last confirmed result before repeating any action. |
| A checkpoint write | `brain recover --dry-run` | Review the proposed repair, then use `brain recover --apply`. |
| A managed upgrade | `brain upgrade` with the target CLI | Use `brain upgrade --resume` or `brain upgrade --rollback` while the journal is available. |

Keep a separate backup before upgrading. Recovery stops if it finds unexpected edits.

### Choose how your agent works

The package includes role descriptions and reusable instructions for tasks such as reviewing evidence, recording decisions, and preparing a handoff. Profiles add guidance for software, scientific research, product, business, personal, and multi-agent projects.

Project Brain doesn't run a background recorder. Your agent needs access to the repository and must follow the instructions to save information. It can only record conversations you make available to it.

## Before you share a repository

**Anyone who can read the repository can read the history you commit.** Branch scopes help organize records. They don't restrict access.

Review the files under `brain/`, including message text and handoff notes, before pushing. Keep secrets and personal information out of records. Treat HTML snapshots and JSON exports as private copies. If a repository is becoming public, review its Git history as well as the current files.

### Publish a clean copy

Keep a reviewed list of product files in `.brain-publish.json`. Each entry pins one file by its SHA-256 digest. New files stay out until you explicitly include them.

```sh
brain publish --dry-run
brain publish --audit
brain publish --export ../public-copy
```

The [publishing guide](docs/PUBLISH.md) shows how to prepare the list and review an update. These commands never push to a remote.

## Documentation

The [format specification](specification/FORMAT.md) and [changelog](CHANGELOG.md) are in English. The detailed guides below are in Persian.

[Installation and migration](docs/INSTALL.md) · [CLI reference](docs/CLI.md) · [Daily workflow](docs/GUIDE.md) · [Conversation viewer](docs/VIEWER.md) · [Device handoff and recovery](docs/CONTINUITY.md)

### Development

From a checkout of this repository, use a fresh virtual environment.

```sh
python -m pip install . pytest
python -m pytest -q
```

For a quick performance check, run `python benchmarks/scale.py --groups 50` and `python benchmarks/transcripts.py --count 200`. Both build synthetic histories in temporary directories. See [the tests](tests/) for more examples.

## License

[MIT](LICENSE)
