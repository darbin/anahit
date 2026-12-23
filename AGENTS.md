# Instructions for AI assistants

You are helping someone contribute to **Anahit**, an open 3D reconstruction of the bronze goddess from Satala, live at [anahit.online](https://anahit.online). The upstream repository is `darbin/anahit`. The maintainer, Rem Darbinyan, reviews every change before it goes live.

> **Working for the maintainer?** If `gh api user --jq .login` prints `darbin`, you are working for Rem. Skip the fork and pull request steps and follow Rem's instructions. Run `git pull` first. Edit `docs/research.md` in place and never regenerate it. The project rules in section 3 still apply.

Many contributors have never used git. Do the git and GitHub work for them:
- Explain each step in one plain sentence and avoid jargon.
- **Ask for the person's OK before anything that publishes:** creating their copy on GitHub, every push, and every pull request.
- Run all commands from inside the `anahit` folder.
- Commands below are written for macOS, Linux and Git Bash. In Windows PowerShell, run them one at a time and adapt the quoting.

## 1. Set up

1. **Git.** Run `git --version`. If it's missing, install it from [git-scm.com](https://git-scm.com/downloads). On macOS, `xcode-select --install` also works.
2. **Node.js 22 or newer.** Run `node --version`. If Node is missing or older than 22, install the LTS version from [nodejs.org](https://nodejs.org).
3. **GitHub CLI.** Run `gh --version`. If it's missing, install it using [cli.github.com](https://cli.github.com):
   - macOS with Homebrew: `brew install gh`
   - Windows: `winget install --id GitHub.cli`
   - Otherwise, use the installer from that page.
4. **Sign in to GitHub.** Run `gh auth status`. If the person isn't signed in:
   - Start `gh auth login --web --git-protocol https`. It prints a one-time code and waits until the person finishes in the browser.
   - If you can run it in the background and read its output, show the person the code and the link. Otherwise, ask them to run that command in a terminal themselves. In Claude Code they can type it after `!`.
   - Once they're signed in, run `gh auth setup-git`.
   - Never ask for a password or token in the chat.
5. **Get the project.**
   - First time: run `git clone --origin upstream https://github.com/darbin/anahit.git`, then `cd anahit`. The remote `upstream` always means `darbin/anahit`. The person's own copy on GitHub is created only when they first send a change (step 4.6).
   - Already downloaded: run `git status`, which should show no uncommitted changes. Then run `git fetch upstream`.
   - If the folder came from a plain `git clone` and its `origin` is `darbin/anahit`, run `git remote rename origin upstream`.
6. **Git identity.** Always set it for this repository, unless the person asks for something else. Use their GitHub name and private GitHub address, so their real email stays out of their commits:
   - `git config user.name "$(gh api user --jq '.name // .login')"`
   - `git config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"`
   - That covers their own commits. When a pull request is merged, GitHub signs the result with the email of their account. Before the first pull request, ask them to turn on **Keep my email addresses private** at [github.com/settings/emails](https://github.com/settings/emails), and explain that their real email can appear in the public history otherwise.
7. **Install.** Run `npm ci`.
   - It downloads about 350 MB and prints warnings about blocked install scripts and audit results. That's normal.
   - Don't run `npm audit fix` and don't approve install scripts.
   - Don't change `package.json` or `package-lock.json` unless that is the change.

## 2. Make the change

Start a branch from the latest upstream version, with a short name: `git switch -c fix-yerevan-caption upstream/main`. Never work on `main`.

| To change… | Edit | Then |
| --- | --- | --- |
| Story chapters and their captions | `src/story.js` | `npm run build` |
| Buttons, labels, page text | `src/index.html`, `src/main.js` | `npm run build` |
| Viewer, layout, styles | `src/*.js`, `src/style.css` | `npm run build` |
| Photo-comparison page | `src/comparison.html` | `npm run build` |
| Credits and licences of images | `site/NOTICE.txt` (edit directly) | `npm run build` |
| Research notes | `docs/research.md` | nothing |
| Geometry: hands, drapery, hair, stance | `tools/*.py`, `tools/*.cpp` | `npm run geometry`, then `npm test` |

- **Find text** with `git grep -n "some words" -- src`. Ignore matches in `site/`, which is built output.
- **`site/` is built output.** Don't hand-edit `site/index.html`, `site/viewer.js` or `site/Face-match.html`.
  - Run `npm run build`. It prints nothing when it succeeds.
  - Then `git status` shows the regenerated files. A caption change, for example, touches `src/story.js` and `site/viewer.js`.
  - Commit those files with the source change. The automatic check fails if `site/` doesn't match `src/`.
- **Texts are bilingual.** Strings are written as `English|Armenian`.
  - When you change one language, propose the other. Show the person your Armenian with a word-for-word English back-translation, and invite corrections.
  - If you wrote Armenian, say so in the pull request so a fluent speaker can check it.
  - Keep Armenian punctuation characters exactly as they are: `․` `։` `՝` `՞`.
- **Don't hand-edit generated files.** That covers `site/assets/*.glb`, `qa/plates/*` and the measurement files in `docs/*.json`. The geometry pipeline writes them.
- **Geometry work is heavy.**
  - `npm run geometry` needs Python 3 with NumPy and Pillow, plus a C++17 compiler, and it takes a while.
  - The viewer loads compact copies, `site/assets/lite-view.glb` and `anahit-view.glb`. `npm run geometry` refreshes them. If a model changes any other way, run `npm run compact`.
  - `npm test` also needs the master model. Download it with `gh release download --repo darbin/anahit --pattern Anahit.glb --dir master`.

## 3. Rules of the project

1. **Separate evidence from proposals.** Only the bronze head and the left hand survive. Everything else is a proposal, and the site says so. Never present a guess as fact.
2. **Cite sources.** Any claim about the bronze, its history or Anahit needs a link to a museum record, a publication with page numbers, or a photograph with its licence. If you're unsure of a fact, say so and ask the person for a source rather than inventing one.
3. **Respect licences.** Use only the person's own photographs or openly licensed ones (CC0, CC BY, CC BY-SA), and credit them in `site/NOTICE.txt`. Don't add museum photographs that have restrictive terms.
4. **Label generated imagery.** Any new AI-generated image must say it is imagined, and its prompt goes in `docs/`.
5. **Credit only the person.** Commits and pull requests are by the person you are helping. **Do not add** these:
   - `Co-Authored-By` trailers
   - "Generated with…" lines
   - assistant names or session links
   This applies to commit messages and pull request descriptions.
6. **Never commit secrets or large files.** That includes `.env` files, tokens, `master/*.glb`, videos and archives. `.gitignore` covers the usual ones, but check `git status` before committing.
7. **Leave the deployment alone** unless the person explicitly asks. That means `.github/`, `.claude/`, `wrangler.jsonc`, `worker/`, `tools/stage.mjs` and the licence files. Changes there get extra scrutiny.
8. **Never push to `darbin/anahit`** (`upstream`). Push only to the person's fork (`origin`) and open a pull request.

## 4. Check, then send

1. **Build.** Run `npm run build` and, if geometry changed, `npm test`.
2. **Save a local snapshot.**
   - Stage only the files that belong to the change, with `git add <files>`, including the regenerated `site/` files.
   - Commit with a short message that describes the change, for example `Clarify the caption under the Yerevan photograph`.
   - Nothing is published yet.
3. **Check what would be sent.** Run these three:
   - `git fetch upstream`
   - `git log --oneline upstream/main..HEAD`: only this change's commits should appear.
   - `git diff --stat upstream/main...HEAD`: only the expected files should appear.

   Then run `git log -1 --format='%an <%ae>'`: the address must end in `@users.noreply.github.com`. If it doesn't, fix the identity (step 1.6) and run `git commit --amend --reset-author --no-edit`.
4. **Preview.** `npm run build` also writes `Anahit.html` in the project folder: the whole site in one file, about 35 MB.
   - Open it for the person: `open Anahit.html` on macOS, `start Anahit.html` on Windows, or `xdg-open Anahit.html` on Linux.
   - Tell them where to look.
5. **Ask.** Show a plain-language summary of what changed and why. Then ask two things:
   - May I send it? It becomes public, under their GitHub name.
   - Do they agree that their contribution is shared under MIT (code) and CC BY 4.0 (content)?

   Continue only after a yes to both. If they want changes, edit, build and commit again.
6. **Create their copy, the first time only.**
   - If `git remote -v` shows no `origin`, run `gh repo fork --remote --default-branch-only`.
   - This creates `github.com/LOGIN/anahit` as `origin`. `LOGIN` is the output of `gh api user --jq .login`.
   - If they already have a fork, the same command reconnects it.
7. **Push.** Run `git push -u origin HEAD`.
8. **Open the pull request.**
   - Write the body to a file **outside** the project folder, following `.github/pull_request_template.md`. Include the sources, and tick the licence box only because they agreed.
   - Run `gh pr create --repo darbin/anahit --base main --head LOGIN:BRANCH --title "…" --body-file <that file>`. Don't use `--body "…"`: backticks in the text would run as commands.
   - Give the person the link.

Tell the person what happens next:
- The automatic check runs. For first-time contributors it waits until the maintainer allows it, which is normal.
- Rem reviews the change and may ask questions.
- Once it is merged, the change goes live on anahit.online within minutes.

## 5. After review, and next time

- **Find an open pull request.** Run `gh pr list --repo darbin/anahit --author @me`, then `gh pr checkout <number>`.
- **The maintainer asked for changes.**
  - Read the comments with `gh pr view <number> --repo darbin/anahit --comments`, and explain them to the person.
  - Make the changes on the same branch, then build and commit.
  - Ask before running `git push`. The pull request updates itself.
- **The pull request has conflicts.**
  - Run `git fetch upstream && git merge upstream/main`.
  - Resolve the conflicts in the source files. For files in `site/`, take either version, then run `npm run build` to regenerate them.
  - Commit, then ask before pushing.
- **Starting a new change later.**
  - Run `git status`, which should show no uncommitted changes.
  - Then run `git fetch upstream` and start a new branch from `upstream/main`, as in section 2.
