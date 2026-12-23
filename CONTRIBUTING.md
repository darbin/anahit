# Contributing to Anahit

Thank you for helping to rebuild her. You don't need to write code to contribute.
A better source, a sharper photograph, a corrected translation or a careful eye on a fold of cloth all count.

## Ways to help

| You are… | You could… |
| --- | --- |
| A historian, archaeologist or museum professional | Correct a date, a provenance detail or an identification, and cite the record |
| An Armenian speaker | Improve the Armenian texts on the site |
| A sculptor or 3D artist | Propose better hands, drapery, stance or hair, in `tools/` or as a model |
| A photographer | Contribute openly licensed photographs of the fragments |
| A developer | Improve the viewer, performance on phones, accessibility |
| Anyone | Report something broken or unclear on [anahit.online](https://anahit.online) |

If you're unsure, open an [issue](../../issues/new/choose) first and describe what you have in mind.

**Never used git?** [Contribute with Claude or Codex](docs/contribute-with-ai.md). You describe the change in plain words, and your AI assistant follows [AGENTS.md](AGENTS.md) to make it and send it for review.

## Ground rules for evidence

1. **Separate evidence from proposals.** Only the bronze head and left hand survive. Everything else is a proposal, and the site says so. Keep it that way.
2. **Cite sources.** Any claim about the bronze, its history or Anahit needs a link: a museum record, a publication with page numbers, or a photograph with its licence.
3. **Respect licences.** Use only your own photographs or openly licensed ones (CC0, CC BY, CC BY-SA), and credit them in [`site/NOTICE.txt`](site/NOTICE.txt). Museum photographs with restrictive terms can't be added to this repository.
4. **Label generated imagery.** The sitter portraits and the Garni backdrop are imagined. Any new generated image must say so, and its prompt goes in [`docs/`](docs/).

## How a change goes live

```text
fork → branch → change → pull request → automatic check → review → merge → anahit.online
```

1. **Fork** this repository and create a branch.
2. **Make your change.** For website changes, edit files under `src/`, then run `npm run build` and commit the regenerated `site/` files with it.
3. **Open a pull request** and fill in the template. The **check** job rebuilds the site and verifies that it can be deployed. It runs with no access to any secrets.
4. **Review.** The maintainer reviews every pull request. Expect questions about sources.
5. **Merge and deploy.** Once your pull request is approved and merged into `main`, it deploys to [anahit.online](https://anahit.online) automatically, usually within a few minutes.

Only the maintainer can merge into `main`. Direct pushes and force-pushes to `main` are blocked.

## Working locally

Requirements: Node.js 22 or newer. For geometry work you also need Python 3 with NumPy and Pillow, and a C++17 compiler.

```sh
npm ci              # install dependencies
npm run build       # rebuild site/ from src/ (also writes offline Anahit.html and Face-match.html)
npm run serve       # http://127.0.0.1:8000
```

| Task | Command | Notes |
| --- | --- | --- |
| Rebuild all geometry, reports and plates | `npm run geometry` | Compiles the tools in `tools/*.cpp`, then rebuilds every mesh |
| Geometry and fitting checks | `npm test` | Needs the compiled rasterizer and `master/Anahit.glb` from the [latest release](../../releases/latest) |
| Browser checks | `npm run test:viewer` | Needs Playwright Chromium: `npx playwright install chromium` |
| Preview the Cloudflare build | `npm run stage && npx wrangler dev` | Serves `dist/` the way anahit.online does |

The master mesh, about 140 MB, is larger than GitHub allows in a repository. Download it from the [releases](../../releases/latest) and place it at `master/Anahit.glb`.

## Licensing of contributions

By submitting a pull request, you agree that your code is licensed under the [MIT License](LICENSE) and your other content under [CC BY 4.0](LICENSE-CONTENT.md), as for the rest of the project.
