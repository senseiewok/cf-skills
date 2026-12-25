# Use a skill with no install: upload or paste

Most people on a care team will never open a terminal. This page lists the forms of a skill that need none: a file to upload, text to paste, and a spreadsheet that needs no AI at all. So far these are built for one skill, [`cf-qi-team`](../.claude/skills/cf-qi-team/SKILL.md).

We read the help pages named below on 21 December 2026. Apps change their menus, plans and limits often: check the app's own page before you rely on anything here. Where each form has been tried, and where not yet: [tested-with.md](tested-with.md). **None of the uploads below has been tried in the app itself yet**; they were built to each page's stated layout and checked by this repository's tests.

> **Before you start**
>
> Use the AI tool your organisation approves, and check its AI policy first. Never put patient information into a chat: no names, dates of birth, record numbers, or tables with one row per person.

## Pick a form

| You have | Use | File |
| --- | --- | --- |
| Claude (web or desktop app) with Skills turned on | Upload the skill | [cf-qi-team.zip](../portable/cf-qi-team/cf-qi-team.zip) |
| ChatGPT in a Business, Enterprise, Healthcare or Edu workspace with Skills | Upload the skill | [cf-qi-team.zip](../portable/cf-qi-team/cf-qi-team.zip) |
| Microsoft 365 Copilot (Premium) with skills | Upload the skill | [cf-qi-team-flat.zip](../portable/cf-qi-team/cf-qi-team-flat.zip) |
| Gemini app with skills (personal account) | Upload the skill | [cf-qi-team-flat.zip](../portable/cf-qi-team/cf-qi-team-flat.zip): the page asks for SKILL.md at the top of the zip or folder. If it asks for a folder named like the skill, unzip [cf-qi-team.zip](../portable/cf-qi-team/cf-qi-team.zip) and upload the folder |
| A tool with an instructions field of about 8,000 characters (for example Microsoft Agent Builder, a ChatGPT or Claude project) | Paste the instructions; attach the reference file | [cf-qi-team-instructions.txt](../portable/cf-qi-team/cf-qi-team-instructions.txt), [cf-qi-team-reference.txt](../portable/cf-qi-team/cf-qi-team-reference.txt) |
| Any chat assistant, nothing else | Paste a box into the first message | [paste-ready.md](../.claude/skills/cf-qi-team/references/paste-ready.md) |
| A spreadsheet program and no AI | Type totals into the run chart sheet | [run-chart.xlsx](../.claude/skills/cf-qi-team/assets/run-chart.xlsx) |
| A coding agent (Claude Code, Copilot CLI, Cursor and others) | Install the folder | [install.md](install.md) |

To download a file from GitHub, open its link and use the download button at the top right of the file view.

## What each form can and cannot do

| Form | Rules it carries | Run chart reading | Templates and reference pages |
| --- | --- | --- | --- |
| Uploaded skill | All | Yes, where the app runs code; otherwise it lays out the hand count, or you use the sheet | All |
| Instructions file (a test keeps it at 7,900 characters or fewer) | The box rules and the eleven QI rules, in full sentences; some are shortened | It lays out the hand count for you; no verdict unless the tool runs code | Only if the reference file is attached, and then only what the tool finds in it |
| STANDARD box (3,300 characters) | The most important rules, in short form | No verdict; hand count | None |
| SHORT box (1,200 characters) | The safety rules and one line of QI rules | No | None |
| Run chart sheet | None: it is not an assistant | Yes, up to 40 periods. It does not check small numbers | None |

A tool that searches an attached file does not always read all of it. That is why the rules go in the instructions field and the reference file holds reference material only.

## What we read

| App | What its page says | Page |
| --- | --- | --- |
| Claude | A skill is uploaded as a zip with the skill folder as its root. Name at most 64 characters, description at most 1,024 | [support.claude.com, How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) |
| Microsoft 365 Copilot | Upload SKILL.md alone, or a zip with SKILL.md at its root and no folder above it. Keep SKILL.md under 20,000 characters. Scripts have no network access and cannot install packages. Copilot (Premium) only, not Copilot Chat (Basic) | [learn.microsoft.com, Build Copilot Chat skills](https://learn.microsoft.com/plugins/build-copilot-chat-skills) |
| ChatGPT | Skills are for eligible Business, Enterprise, Healthcare and Edu users; an upload is scanned first. The help page does not state the zip layout. Custom GPTs were retired on 11 December 2026 for most plans, so we do not build one | [help.openai.com, Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), [GPT retirement](https://help.openai.com/articles/20001519) |
| Gemini app | Skills made elsewhere can be imported by uploading a SKILL.md, a folder or a zip of at most 100 MB with SKILL.md at its top; the folder name must match the skill name; hidden files can fail an upload; scripts that need the internet are not supported; personal accounts for people over 18 | [support.google.com, Gemini skills](https://support.google.com/gemini/answer/18560919?hl=en), [Use skills](https://support.google.com/gemini/answer/17094296?hl=en) |

`cf-qi-team` was shaped to the strictest of these: its SKILL.md is under 20,000 characters, its run chart script uses the standard library only and no network, and the one script that needs a network (the reference checker) is optional.

## Sharing the zip

To pass the skill to a colleague, send them the zip that fits their app and this page. Each person uploads it into their own account; nothing is installed for a whole organisation unless its administrator does that. Listing the skill in a public store is a separate step with its own review: see [stores.md](stores.md).

## For maintainers

`python scripts/make_portable.py` builds the four files in `portable/cf-qi-team/` from the skill folder; `--check` fails when one is out of date. The zips leave out tests, caches and maintainer notes, and links that point outside the skill folder become full web addresses. The run chart sheet is built by the skill's own `scripts/make_run_chart_sheet.py`.
