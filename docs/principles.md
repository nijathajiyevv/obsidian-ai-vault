# Principles

Each decision here has a reason and a cost.

## 1. Plain files first

Notes are Markdown files in a folder. An agent needs no special connection to read them, Git can track them, and they still open if I stop using Obsidian.

**The cost:** no live database. Tables are views over files, so the fields in those files must be right.

## 2. One rulebook, in the vault

`CLAUDE.md` sits in the root of the vault. Each agent that works there gets one short instruction: *read that file and follow it*. When a rule changes, I change it once.

**The cost:** the file must stay short enough to follow. A rule that a script can check should also be in the script.

## 3. Reading is free, writing needs a yes

An agent may search and read without asking. For any change, it shows the exact lines first. A yes covers only the change I saw.

"I updated your note" is not a report. A diff is.

**The cost:** speed. For a large change I approve one batch, not eighty single edits. I accept this because a silent wrong edit in a notes vault can stay hidden for months.

## 4. Fixed fields, fixed words

Every note has the same six fields, and `type` and `status` come from a short list. Obsidian Bases filter on the exact word, so one wrong capital letter hides a note from its table.

**The cost:** the list of types will feel too small one day. Add a type in `CLAUDE.md` and `rules.json` together, never in one note.

## 5. One topic, one note

Before adding an idea, the agent searches for the same topic and adds to that note. Ten thin notes on one subject are hard for a person and worse for an agent, which may find only one of them.

## 6. An index for the agent, a log for the person

`index.md` answers "what exists?" in one line per note. The agent reads one file, then opens the right one.

`log.md` answers "what happened?". It only grows. Together with one commit per approved change, it gives a history I can read and undo.

**The cost:** two extra files to update on every change. That is why the rulebook puts them in the same diff, and the checker reports a note that is missing from the index.

## 7. Use rules for rules, and agents for judgment

A broken link is a fact. A script finds it every time, for free. "These two notes say opposite things" needs judgment, so an agent looks for that.

| Check | Who |
|---|---|
| Missing field, wrong value, broken link, wrong date | Script |
| Two notes on the same topic, facts that conflict, a plan that is out of date | Agent |
| What to keep, merge or delete | Me |

## 8. Separate vaults for separate lives

Work and private notes are in different vaults, with a different agent for each. The work agent's job does not include private notes. A separate folder is a good habit, but only real file permissions stop an agent from opening it, so set those too.

## 9. Add context, not chores

By default the agent writes down facts, decisions, numbers and dates. It does not invent tasks, next steps or open questions. Notes that fill up with tasks nobody asked for stop being useful.

## What this setup is not

- **Not a security wall.** `CLAUDE.md` is an instruction. A model can miss it. Use file permissions, Git and backups for the hard limits.
- **Not a finished method.** I change it when something breaks. This is the version from December 2026.
