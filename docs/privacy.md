# Share the setup, not your life

A vault holds more than you remember. This is how I made this repository from a private one.

## Build new, do not clean old

I did not copy my vault and delete the private parts. I started with an empty folder and wrote each file again, with made-up examples. This matters for two reasons:

- With a cleaned copy, one missed file is a leak. With an empty folder, nothing is there until you put it there.
- Git remembers. A file that you delete today is still in yesterday's commit. A new repository has no yesterday.

## What gives you away

| Place | Example |
|---|---|
| Notes | Names, health, money, clients, addresses |
| File and folder names | A folder named after a person or a street |
| Rulebooks and agent instructions | Phone numbers, account names, folder paths |
| `.obsidian` folder | Recent files in `workspace.json`, keys in plugin settings |
| Base files and templates | Real folder names, real categories |
| Links | Calendar links, shared drives, webhook addresses |
| Images | Faces, browser tabs, location data in the file |
| Git | Your email address in every commit |

## Check before you publish

```bash
python tools/privacy_scan.py .
```

The scanner looks for emails, phone numbers, keys, home folder paths, ids and IP addresses. It cannot know that a street name is yours. Put your own words in a file named `.private-terms`, one per line: family names, clients, streets, account names. Git ignores that file.

Then read every file yourself. The scanner finds patterns. It does not understand meaning.

For commits, use the [private email address that GitHub gives you](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address).

## If a secret was published

Change the password or key first. Deleting the file does not help: somebody may already have a copy.
