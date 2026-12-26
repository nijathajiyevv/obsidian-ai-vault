# Obsidian AI Vault

[![check](https://github.com/nijathajiyevv/obsidian-ai-vault/actions/workflows/check.yml/badge.svg)](https://github.com/nijathajiyevv/obsidian-ai-vault/actions/workflows/check.yml)

**A notes vault that AI agents can read, search and edit without breaking it or changing things behind your back.**

An AI agent is only as good as the context it gets. I keep that context in [Obsidian](https://obsidian.md): plain text files, on my own disk, in a structure that both a person and an agent can follow. This repository is the general version of my setup. You get the rules, the structure, the templates and a checker. You don't get my notes: every person, company and meeting here is made up.

## The idea

```mermaid
flowchart LR
    You([You]) -->|ask| Agent[AI agent]
    Rules[CLAUDE.md<br>the rulebook] -->|read first| Agent
    Vault[(Vault<br>Markdown files)] -->|read freely| Agent
    Agent -->|proposed diff| Gate{You approve?}
    Gate -->|yes| Commit[Write and commit]
    Gate -->|no| Agent
    Commit --> Vault
    Lint[vault_lint.py] -.->|read-only check| Vault
```

Reading is free. Writing needs a yes. A script checks the result.

## What problem each part solves

| Problem | What I do about it | Where |
|---|---|---|
| An agent rewrites notes and you find out later | It shows a diff and waits for approval, per change set | [`vault/CLAUDE.md`](vault/CLAUDE.md), section 1 |
| `book`, `Books` and `reading` all mean the same thing | Fixed fields with fixed values on every note | [`vault/CLAUDE.md`](vault/CLAUDE.md), section 4 |
| An agent reads 300 files to find one | One index line per note, so it opens the right file first | [`index.md`](vault/Setting/index.md) |
| Nobody knows what changed or why | An append-only log, and one Git commit per approved change | [`log.md`](vault/Setting/log.md) |
| Asked for one fact, the agent adds ten tasks | "Add context only" is the default mode | [`vault/CLAUDE.md`](vault/CLAUDE.md), section 2 |
| Rules in a prompt are sometimes missed | A script checks the same rules, the same way, every time | [`tools/vault_lint.py`](tools/vault_lint.py) |

## Try it

You need a recent Obsidian (1.10 or newer), because the tables use Bases with grouping.

```bash
git clone https://github.com/nijathajiyevv/obsidian-ai-vault.git
```

1. In Obsidian, select **Open folder as vault** and choose the `vault` folder.
2. Open `🏠 Home`.
3. Start your AI agent inside the `vault` folder. Claude Code reads `CLAUDE.md` by itself. For another agent, tell it to read that file first.
4. Ask for something small: *"Add an idea: check invoices every Friday."* You should see a diff and `Approve these changes?`, not a finished edit.

Check the vault:

```bash
pip install -r requirements.txt
python tools/vault_lint.py vault
```

```
14 notes checked: 0 errors, 0 warnings
```

The checker is read-only. It looks at frontmatter, links, names, the index, the log, Base filters, file sizes, merge markers and secrets. The allowed values are in [`tools/rules.json`](tools/rules.json), so you can fit it to your own vault.

## What is inside

```
vault/                     Open this folder in Obsidian
├── CLAUDE.md              The rulebook every agent reads first
├── 🏠 Home.md              Start page with live tables
├── Setting/               index.md, log.md, web clipper template
├── 📋 Templates/           One template per kind of note
├── 💡 Ideas & Links/       One note per topic
├── 📇 Contacts/            People and meetings, linked both ways
└── 🗓️ Content Calendar/    From brief to posted
docs/
├── principles.md          The decisions, the reasons and the trade-offs
├── setup.md               Build your own, step by step
└── privacy.md             How to share a setup without sharing your life
tools/                     The vault checker and a privacy scanner
tests/                     Break the vault in one way, expect one finding
```

## Read next

- [Principles](docs/principles.md): why it is built this way, and where it costs something.
- [Setup](docs/setup.md): move your own notes to this structure.
- [Privacy](docs/privacy.md): what to check before you publish anything from a vault.
- [OpenBot Agent Team](https://github.com/nijathajiyevv/openbot-agent-team): the agents that work with a vault like this one.

## About

Built by [Nijat Hajiyev](https://github.com/nijathajiyevv), founder of [Nexus Adv](https://nexusadv.com). I build AI systems that take over admin work, and I start with the process, not the tool: *map the work before you automate it.*

License: [MIT](LICENSE). Not affiliated with Obsidian.
