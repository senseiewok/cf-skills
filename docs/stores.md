# Listing a skill in a store: what each one asks for

This page is for the maintainer. It records what we found on 21 December 2026 about getting a skill listed where people look for skills. **Nothing has been submitted anywhere.** For now the skill is shared as a zip that each person uploads themselves: see [portable.md](portable.md).

How to read this page: an AI research agent opened the vendor pages named here. Several were returned to it as summaries and not as the page text, so re-read a page before acting on a detail from it. Where a page did not say, this page says "not stated".

## The short version

- No vendor takes a bare skill folder into a public store. Each public listing wraps the skill in a plugin or an extension: the skill at `skills/<name>/SKILL.md` plus a small manifest file.
- Three routes need no review and no account beyond GitHub: this repository's own marketplace file, a tagged release made with `gh skill publish`, and the Gemini CLI gallery's automatic crawl.
- The reviewed stores (Anthropic's directory, OpenAI's plugin directory, Microsoft Marketplace, GitHub's awesome-copilot) each need a verified or paying account and a person to submit.
- `cf-qi-team` says "internal only" until a clinician and a patient or family partner have reviewed it. We suggest not submitting it to a reviewed store before that.

## Routes with no review

| Route | What it needs | Have we got it |
| --- | --- | --- |
| This repository as a Claude Code marketplace: `/plugin marketplace add senseiewok/cf-skills` | `.claude-plugin/marketplace.json` | Yes |
| `gh skill install senseiewok/cf-skills cf-qi-team`, and a release made with `gh skill publish` | A public repository, the skill's name equal to its folder name, a release tag, the `agent-skills` topic | Topic yes; no release tag yet |
| skills.sh | Nothing to submit: a skill appears after people install it with `npx skills add` | Yes |
| Gemini CLI gallery | `gemini-extension.json` at the top of the repository, the skill under `skills/<name>/`, the topic `gemini-cli-extension`. A crawler lists it. The Gemini CLI pages carry a notice that it was replaced by Antigravity CLI in June 2026 | No, and probably not worth building |
| A zip, uploaded by each person | See [portable.md](portable.md) | Yes |

## Reviewed stores

| Store | Wrapper it needs | Account and review | Notes |
| --- | --- | --- | --- |
| Anthropic's directory on claude.ai | A plugin folder with `.claude-plugin/plugin.json`, a LICENSE or a `license` field, a README of at least 40 words | A paid Claude plan; submitted at claude.ai/directory/manage; Anthropic checks each version; review time not fixed | Files other than text, images and fonts are held for a reviewer, so the run chart spreadsheet would be held. Names that look like a known brand are held |
| OpenAI plugin directory (ChatGPT and Codex) | A zip with `plugin.json` (display name and short description of at most 30 characters each, a developer name, a category, a square logo) and the skill under `skills/<name>/` | An OpenAI Platform organisation with individual or business verification; automated checks, then a review team; time not stated | Its guidelines say a plugin must not collect or process protected health information. The skill refuses person-level data, which fits, but a reviewer decides |
| Microsoft Marketplace (Microsoft 365 Copilot) | A Microsoft 365 app package built with Microsoft's tools, icons, screenshots, privacy and support links | A verified Partner Center publisher account; Microsoft certification | Each customer's administrator must still allow it. The heaviest route |
| GitHub awesome-copilot | A pull request adding the skill folder, or an issue form for a plugin kept in our own repository with a tagged release | A maintainer reviews; plugins are looked at again every six months | Files under 5 MB each |
| skills.rest (a community site) | The repository link, and a `tags` field in SKILL.md | A form; indexed automatically | A top-level `tags` key is not in the Agent Skills format; we have not added one |

Not routes: Anthropic's `anthropics/skills`, OpenAI's `openai/skills` (deprecated) and Google's `google/skills` do not take outside contributions, and agentskills.io runs no registry. The Gemini app and Gemini Enterprise have sharing between people but no store an outside publisher can submit to.

## The publisher name

The marketplace file in this repository already names the owner "Sensei Ewok Research Lab". Anthropic's and OpenAI's checks both look at names that could be mistaken for a known brand, and OpenAI and Microsoft tie the name to a verified account that cannot easily be changed later. Decide on the name before the first reviewed submission.

## Pages

- Anthropic: [directory publishing](https://claude.com/docs/directory/publish), [plugin submission](https://claude.com/docs/plugins/submit), [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist.md), [plugin reference](https://code.claude.com/docs/en/plugins-reference.md)
- OpenAI: [build plugins](https://developers.openai.com/codex/plugins/build/), [submit plugins](https://developers.openai.com/codex/submit-plugins.md), [plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines.md), [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- Google: [Gemini app skills](https://support.google.com/gemini/answer/17094296?hl=en), [Gemini Enterprise skills](https://docs.cloud.google.com/gemini/enterprise/docs/skills), [Gemini CLI extension releasing](https://geminicli.com/docs/extensions/releasing/)
- Microsoft: [publish plugins](https://learn.microsoft.com/en-us/plugins/publish), [build Copilot Chat skills](https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills)
- GitHub: [awesome-copilot contributing](https://github.com/github/awesome-copilot/blob/main/CONTRIBUTING.md), [gh skill publish](https://cli.github.com/manual/gh_skill_publish), [about agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)
- Community: [skills.sh FAQ](https://skills.sh/docs/faq), [skills.rest contribute](https://skills.rest/contribute)
