# Contribute with Claude or Codex

**You don't need to know git.** Tell an AI coding assistant what you'd like to improve, in plain words. It copies the project to your GitHub account, makes the change, checks it and sends it to Rem for review. Nothing goes live on [anahit.online](https://anahit.online) until Rem approves it.

> **Only want to point something out?** You don't need any of this. [Open an issue](https://github.com/darbin/anahit/issues/new/choose): there are short forms for a source or correction, an idea, or a problem on the site.

## What you need, once

1. **A free GitHub account.** Sign up at [github.com/signup](https://github.com/signup).
2. **One AI coding assistant** on your computer. Either works:
   - **Claude Code.** Install the [Claude desktop app](https://claude.ai/download) and use its **Code** tab. It needs a paid Claude plan. [Setup guide](https://code.claude.com/docs/en/desktop-quickstart)
   - **Codex.** Install the [ChatGPT desktop app](https://chatgpt.com/download) and choose **Codex**. It needs a ChatGPT plan that includes Codex. [Setup guide](https://learn.chatgpt.com/docs/app)
   - If you're comfortable with a terminal, the command-line versions `claude` and `codex` work too.
3. **A folder for the project**, for example `Documents`. The assistant creates an `anahit` folder inside it.

## Step 1. Start the assistant and paste this

Open the assistant and choose the folder from above. Then copy everything in the box and paste it as your first message:

```text
I want to help improve the Anahit project on GitHub: https://github.com/darbin/anahit

I don't know git. Please do all the git and GitHub steps for me, explain each step in plain words, and ask me before you send anything.

First read the project's instructions for AI assistants and follow them:
https://raw.githubusercontent.com/darbin/anahit/main/AGENTS.md
If you can't open that link, download the project with:
git clone --origin upstream https://github.com/darbin/anahit.git
then read AGENTS.md in the anahit folder.

What I want to improve: (describe it here, or leave this line and ask me)
```

## Step 2. What you'll see

- **Permission requests.** The assistant asks before it runs commands on your computer, such as installing the GitHub tool or downloading the project. Read each request and allow it if it concerns this project.
- **A GitHub sign-in.** The first time, the assistant shows a short code and a link, or asks you to run one command. Open the link, enter the code and click **Authorize**. Never paste a password or token into the chat.
- **A download.** The project, about 330 MB, plus about 350 MB of tools, goes into an `anahit` folder. Warnings during the install are normal.
- **A preview.** The assistant opens the rebuilt site from your computer so you can see the change.
- **A summary and two questions.** Before anything leaves your computer, the assistant tells you what it changed. It then asks whether to send it, and whether you agree to share it under the project's open licences.
- **A copy under your name.** The first time you send something, the project is copied to `github.com/YOUR-NAME/anahit`. Your change goes there, and from there to Rem as a **pull request**: your proposed change, waiting for review. The assistant gives you its link.
- **Your name, not your email.** Your change is signed with your GitHub name and a private GitHub address. To keep your email hidden after the change is accepted too, turn on **Keep my email addresses private** in your [GitHub email settings](https://github.com/settings/emails) first.

## Step 3. After you send it

1. An automatic check confirms the site still builds. The first time you contribute, it waits for Rem to allow it, which is normal.
2. Rem reviews the change and may ask a question or request an edit on the pull request page. GitHub emails you when that happens.
3. Once approved and merged, your change goes live on anahit.online within minutes. Your GitHub account is listed as a contributor.

**If Rem asks for changes**, open the assistant in the same `anahit` folder and paste:

```text
My pull request to darbin/anahit got review comments. Please read them, explain them to me, fix what was asked and update the pull request.
```

## Coming back later

Open the assistant in your `anahit` folder (the project folder itself) and paste:

```text
Bring my copy of Anahit up to date with darbin/anahit, then help me with: (describe it here)
```

## Ideas for a first contribution

- "The Armenian caption under the Yerevan photograph has a typo. It should read …"
- "Add this source to the research notes: [link]. It describes when the hand was acquired."
- "On my phone, the buttons cover the title. Please fix the layout for small screens."
- "Make the folds of the mantle on the left side deeper, and show me a preview before you send it."

## Good to know

- **AI makes mistakes, especially about history.** Ask the assistant where a fact comes from, and check the source yourself. The project only accepts claims with a source. See the [ground rules](../CONTRIBUTING.md#ground-rules-for-evidence).
- **Your change is credited to you.** The project's instructions tell the assistant not to add its own name to your work.
- **Browser-only versions** of these assistants, such as Claude Code on the web and Codex cloud, may also work, but their steps differ. This guide is written for the desktop apps.
- **Stuck?** [Open an issue](https://github.com/darbin/anahit/issues/new/choose) and describe what happened.
