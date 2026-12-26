# Setup

You can start with the sample vault, or move your own notes step by step.

## Start with the sample

1. Copy the `vault` folder to where you keep your notes.
2. Open it in Obsidian with **Open folder as vault**.
3. Delete the sample notes. Their names are in `Setting/index.md`. Remove those lines too.
4. Read `CLAUDE.md` and change the folder table to fit your work.
5. Make the same changes in `tools/rules.json`.

## Move an existing vault

Do this in small steps. A bulk edit of hundreds of notes is hard to check.

1. **Make a backup.** Copy the whole folder.
2. **Put it in Git**, in a private repository. Every later step can then be undone.
3. **Add `CLAUDE.md`** with only sections 1 and 2: approval, and context only. This already changes how an agent behaves.
4. **Choose one folder**, such as your ideas. Add the six fields to those notes.
5. **Add one Base** for that folder. Now the fields give you something back.
6. **Run the checker** and fix that folder.
7. Repeat with the next folder.

## Core features to turn on

Settings, then Core plugins: Bases, Templates, Properties view, Backlinks, Quick switcher.

In **Files and links**, turn on **Automatically update internal links**. In the sample vault it is already on.

## Optional community plugins

The sample vault works without them. These are some that I use:

| Plugin | Why |
|---|---|
| [Git](https://github.com/Vinzent03/obsidian-git) | Backup and history from inside Obsidian |
| [Iconic](https://github.com/gfxholo/iconic) | Icons for folders and files |
| [Excalidraw](https://github.com/zsviczian/obsidian-excalidraw-plugin) | Drawings inside the vault |

A community plugin is code that runs on your notes. Install few, and only ones you trust.

## Save web pages to the vault

`vault/Setting/web-clipper-link.json` is a template for the official [Obsidian Web Clipper](https://obsidian.md/clipper). Import it in the clipper settings. A saved page then has the right fields and lands in the right folder. Add its line to the index later, or let your agent propose it.

## Sync

Use one main way to sync. Two tools that write the same files at the same time create conflicts. If an agent works on a server, give it its own Git copy and let it push only approved commits.

## Check on every push

[`check.yml`](../.github/workflows/check.yml) runs the checker on GitHub. It works the same in a private repository.
