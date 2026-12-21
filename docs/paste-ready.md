# Where to paste a paste-ready box

We read these help pages on 8 October 2026. Apps change often, so check the app's own help page.

Six CF skills in this repository have a `paste-ready.md` file: [`cf-ai-safe-use`](../.claude/skills/cf-ai-safe-use/references/paste-ready.md), [`cf-plain-language-rewrite`](../.claude/skills/cf-plain-language-rewrite/references/paste-ready.md), [`cf-visit-prep`](../.claude/skills/cf-visit-prep/references/paste-ready.md), [`cf-answer-check`](../.claude/skills/cf-answer-check/references/paste-ready.md), [`cf-ai-tool-review`](../.claude/skills/cf-ai-tool-review/references/paste-ready.md) and [`cf-qi-team`](../.claude/skills/cf-qi-team/references/paste-ready.md). Each file has two boxes (blocks) of plain text: SHORT and STANDARD. You copy one box into an AI app. There is nothing to install.

**Use the standard box where your tool accepts it; if your tool says the text is too long, use the short box.**

**Where the boxes have been tried, and where not yet:** [tested-with.md](tested-with.md). Claude models have been run; Gemini, ChatGPT and Microsoft Copilot are still pending, so do not assume the boxes work there.

> **Before you paste**
>
> - If you are on a care team, use the AI tool your organisation approves. If the question is about your own or your family's health, think about who can see your chats. A work account belongs to your workplace, so check its policy, or use a personal account.
> - **For clinical staff & multidisciplinary care teams:** Looking for a hospital-ready baseline that knows CFTR genetics, modulators, and strict HIPAA zero-PHI rules? See the dedicated [CF Care Team AI Baseline & Prompt Guide](care-team-prompt.md).
> - Do not put patient information in: no names, dates of birth, record numbers, places or rare details.
> - Settings and plans differ, and these pages change. Check the official page for your product and plan.

## The simplest way, in any product

1. Start a new chat.
2. Paste the box. Below it, in the same message, write your question. Then send.
3. If the assistant answers something else, or says the text is too long, start a new chat and use the short box.

Start a new chat for each task. This needs no settings, only a chat box.

The rest of this page says where to paste in four common products. It uses only what their makers' help pages said when we read them. Research, not medical advice.

## Claude

| Feature | Steps | Limit | Official page |
| --- | --- | --- | --- |
| Instructions for Claude (your account) | Click your initials in the lower left corner, select "Settings", then under "Instructions for Claude" describe your instructions | No limit stated on the page we read | [Understanding Claude's personalization features](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features) |
| Project instructions | Open Projects, click "+New Project", give it a name and description, click "Set project instructions", add the box and click "Save instructions" | No limit stated on the page we read | [How can I create and manage projects?](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects) |
| Organization instructions (Team and Enterprise plans; Owners and Primary Owners) | Organization settings, then Organization and access, then the Organization instructions section; enter the text and click "Save changes" | "The maximum length is 3,000 characters." | [Set organization instructions](https://support.claude.com/en/articles/14546867-set-organization-instructions) |

The personalization page says "Projects are available to all users, including those with free Claude accounts". But our tool's summary of a comparison on the same page said project instructions are for paid plans only. We could not settle this, so check in your account. For organization instructions the page says "When both are set, organization instructions take precedence."

**Data use, read 2026-10-08.** Consumer plans: "We will use your chats and coding sessions (including to improve our models) if: 1. You choose to allow us..." ([Is my data used for model training?](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training), updated 16 March 2026). Workplace plans: that page covers consumer products. It points to a separate article for commercial products, which we did not read.

## Gemini

| Feature | Steps | Limit | Official page |
| --- | --- | --- | --- |
| Gems | At gemini.google.com, open the sidebar, click Gems (or Settings and help, then Gems), click New Gem, "Enter a name and instructions for your Gem", optionally add files under Knowledge, then Save | No limit stated on the page we read | [Use Gems in Gemini Apps](https://support.google.com/gemini/answer/15146780?hl=en&co=GENIE.Platform%3DDesktop) |
| Instructions for Gemini | Settings & help, then Personal Intelligence, then Instructions for Gemini; click Add +, enter the box, click Submit | No limit stated on the page we read | [Manage what Gemini remembers about you and customize responses](https://support.google.com/gemini/answer/16598625?hl=en&co=GENIE.Platform%3DDesktop) |

For Gems the page says: "To create and use Gems with a personal Google Account, you must also be 13 (or the applicable age in your country) or over." The Instructions page lists requirements such as age, plan and country. We could not tell whether they apply to Instructions for Gemini or only to Memory. Check the page.

**Data use, read 2026-10-08** ([Gemini Apps Privacy Hub](https://support.google.com/gemini/answer/13594961?hl=en), updated 24 September 2026). Personal accounts with Keep Activity off: "Your future chats won't appear in your Activity, and won't be used to train our AI models, unless you choose to send Google feedback." With Keep Activity on, the page says: "don't enter data that's confidential or that you wouldn't want a reviewer to see". Work and school accounts: "If you have a work or school Google Account, your use of Gemini Apps may be subject to different data handling terms."

## Microsoft Copilot

Microsoft's page says: "Microsoft 365 Copilot is now named Microsoft Copilot, and Microsoft 365 Copilot Chat is now named Microsoft Copilot Chat."

| Feature | Steps | Limit | Official page |
| --- | --- | --- | --- |
| Agent Builder, Instructions field (work accounts) | In Microsoft 365 Copilot, select New agent, then Skip to configure; on the Configure tab enter a name, description and the box as instructions; test it on the Try it tab | "Character limit of 8,000 characters." | [Build agents in Agent Builder](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-build-agents) |
| Consumer Copilot app | We could not find out whether it has a custom instructions feature. The privacy page we read mentions none. Paste the box as the first message of a new chat | No limit stated on the page we read | [Privacy FAQ for Microsoft Copilot](https://support.microsoft.com/en-us/topic/privacy-faq-for-microsoft-copilot-27b3a435-8dc9-4b55-9a4b-58eeb9647a7f) |

At work, "Admins have full control to select which agents are allowed in their organization."

**Data use, read 2026-10-08.** Work accounts: "Prompts, responses, and data accessed through Microsoft Graph aren't used to train foundation LLMs, including those used by Microsoft Copilot." ([Data, Privacy, and Security for Microsoft Copilot](https://learn.microsoft.com/en-us/microsoft-365/copilot/microsoft-365-copilot-privacy)). Consumer app: except for "certain categories of users or users who have opted out", "Microsoft uses data from Bing, MSN, Copilot, and interactions with ads on Microsoft for AI training." Excluded are "Users signed into Copilot with an organizational Entra ID account" ([Privacy FAQ for Microsoft Copilot](https://support.microsoft.com/en-us/topic/privacy-faq-for-microsoft-copilot-27b3a435-8dc9-4b55-9a4b-58eeb9647a7f)).

## ChatGPT

We could not read OpenAI's help pages when we wrote this guide. They did not open for our reader. So this guide states no ChatGPT limit, steps or data-use terms. Read the maker's pages yourself:

- custom instructions: [help.openai.com/en/articles/8096356](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions)
- GPTs: [help.openai.com/en/articles/8554397](https://help.openai.com/en/articles/8554397-creating-and-editing-gpts)
- data in business plans: [help.openai.com/en/articles/8798634](https://help.openai.com/en/articles/8798634-managing-data-sharing-and-privacy-in-chatgpt-business)

Until you have read them, use the **SHORT** box. It is the safe default.

## Which box fits where

Block sizes in this repository, measured on 2026-12-21: SHORT 1,067 to 1,200 characters (a test keeps each at most 1,200); STANDARD 2,927 to 3,298 (a test keeps each at most 3,300). Sizes count the text inside a box, not the fence lines around it. Each skill's file shows its own sizes above each box.

| Where | Limit we found | SHORT | STANDARD |
| --- | --- | --- | --- |
| Microsoft Agent Builder, Instructions field | 8,000 characters | Fits | Fits |
| Claude organization instructions | 3,000 characters | Fits | Fits for `cf-ai-safe-use`. Over 3,000 characters, so it does not fit, for `cf-ai-tool-review`, `cf-answer-check`, `cf-plain-language-rewrite`, `cf-qi-team` and `cf-visit-prep`: use their short box there |
| Claude account or project instructions; Gemini Gems; Instructions for Gemini | No limit stated on the page we read | Test a paste | Test a paste |
| ChatGPT | Pages not read | Use this one | Read the maker's page first |
| The first message of a new chat | No limit stated on the pages we read | Test a paste | Test a paste |

**Test a paste** means: paste the box and save. Then open it again and check that the last line is still there. If the product refuses the text, or the end is missing, use a shorter box. The pages we read do not say how each product counts characters.

## How we read these pages

Pages read on 2026-10-08. Products change their menus, limits and terms often: check the official page before you rely on anything here.

Quotes are as our reader returned them. Most pages came through a summarising fetch tool. The two Microsoft Learn pages came as raw text.
