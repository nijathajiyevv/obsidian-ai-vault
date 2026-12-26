# CLAUDE.md: vault rules

These rules apply to every AI that reads or edits this vault: Claude Code, a chat assistant, or any connected agent.
Read this file fully before you answer or write.

## 1. Approval (highest priority)

If another rule conflicts with this section, this section wins.

- Do not create, edit, rename, move or delete anything until I approve it in the chat.
- Approval is per change set. An earlier "yes" does not cover new changes.
- Reading, searching and linting need no approval.
- If I cannot be asked (for example in a scheduled run), write nothing. Report what you would have changed.

### Propose first, as a diff

Show the exact change before you write it, in a fenced `diff` block:

- One block per file, with the full path above it.
- `-` is removed, `+` is added, no mark is unchanged context.
- New file: every line as `+`. Deleted file: every line as `-`.
- Rename or move: `old path → new path`.
- Changes to `index.md` and `log.md` are in the same diff, never silent.
- End with one line: `Approve these changes?`

Example:

```diff
💡 Ideas & Links/🗂️ Notes/🧭 Three Buckets.md  (edit)
@@ ## The buckets @@
 Sort every problem into one:

-- Make money
-- Save time
+- Make money
+- Save time
+- Improve quality
```

### Report after writing

- List every file added, edited, renamed or deleted, with its full path.
- Show the final diff. If it differs from the approved one, say so.
- Never write "updated the note". Show the lines.

### Never

- Never delete or overwrite anything silently, not even one line.
- Never add unrequested changes to an approved change set. Propose them separately.
- Never write a password, API key or token into a note.

## 2. Default mode: add context only

- When I ask you to add something, add the facts, decisions, numbers, dates and who said what.
- Do not create checklists, "next actions" or "open questions" unless I ask for them.
- Do not add sections or ideas I did not ask for.

## 3. Structure

- Update the existing note. Do not create a second note on the same topic.
- Every note and folder name starts with one emoji that fits the topic. Exceptions: `Setting` and its files, `_attachments` folders, `.base` files and this file.
- Attachments go in an `_attachments` folder of the main folder, never loose between notes.
- Every Base has its own folder. The `.base` file sits in the main folder, and the notes it lists sit in one subfolder. Example: `💡 Ideas & Links/Ideas & Links.base` lists `💡 Ideas & Links/🗂️ Notes/`.
- If a template exists in `📋 Templates`, make the new note from it.

### Where things go

| What | Folder | Template |
|---|---|---|
| Idea or saved link | `💡 Ideas & Links/🗂️ Notes` | `📄 Idea Template`, `📄 Link Template` |
| Person | `📇 Contacts/👥 People` | `📄 Person Template` |
| Call, meeting or chat | `📇 Contacts/📞 Meetings` | `📄 Meeting Template` |
| Content piece | `🗓️ Content Calendar/🎬 Posts` | `📄 Content Post Template` |

### Ideas and links

- One note per topic. Search the folder first. If a similar note exists, add the new item there under its own heading, with its source and date.
- An idea has `type: document` and `format: idea`.
- A saved link has `type: link`, a `url`, and `format` set to `video`, `article`, `post`, `website` or `resource`.
- A saved link stays `status: New` until I have read or watched it.

### People and meetings

- Each meeting is its own note, named `📞 YYYY-MM-DD Channel - Name`. Its `people` field links to the person.
- Do not paste a conversation into the person's note. That note gets one Timeline row, and shows its meetings with `![[Meetings.base#Person]]`.

## 4. Frontmatter standard

Every note starts with these fields. The names and values are fixed, because the Bases filter on them. `book` and `Books` are two different things to a filter.

| Field | Answers | Rule |
|---|---|---|
| `title` | What is it called? | Same as the file name |
| `type` | What kind of thing is it? | One of: `article`, `book`, `link`, `goal`, `person`, `organization`, `document`, `decision`, `meeting`, `email`, `hub` |
| `created` | When did it start? | `YYYY-MM-DD` |
| `status` | What stage is it in? | One of: `New`, `In progress`, `Done`, `Archived` |
| `tags` | What is the topic? | A list, lowercase |
| `related` | What belongs with it? | A list of `[[links]]` to a hub, a Base or close notes |

- Keep extra fields such as `url` or `source`. Do not delete them.
- Before you link, check that the target exists.

## 5. Index and log

- `Setting/index.md` lists every note in `💡 Ideas & Links/🗂️ Notes` and the main hubs. One line each: `[[Note title]] - one short plain sentence about it`.
- When you add, rename or delete one of those notes, update the index in the same change set.
- When a name changes, fix every link that used the old name.
- `Setting/log.md` is append-only. After each change set, add one line at the bottom: `YYYY-MM-DD what was done`. Never edit an earlier line.
- One approved change set is one Git commit. The log line is the commit message. Commit only the files from that change set.

## 6. Two commands

- **Ingest** (I give you a source): summarize it into the right note, link it to existing notes, update the index and the log.
- **Lint** (only when I ask): run `python tools/vault_lint.py vault` if it is available. Also report notes without links and facts that contradict each other. Change nothing.
