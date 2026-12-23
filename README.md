<p align="center">
  <a href="https://anahit.online"><img src=".github/readme/figure.jpg" alt="The proposed bronze figure of Anahit seen from the side, the front and the back" width="100%"></a>
</p>

<h1 align="center">Anahit · Անահիտ</h1>

<p align="center">
  <b>An open reconstruction of the lost bronze goddess from Satala</b><br>
  A bronze head and a left hand holding cloth survive. This project rebuilds the figure around them, in the open.
</p>

<p align="center">
  <a href="https://anahit.online"><b>Visit anahit.online</b></a> ·
  <a href="https://anahit.online/?inspect=figure">Explore in 3D</a> ·
  <a href="../../releases/latest">Download the models</a> ·
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

<p align="center">
  <a href="https://anahit.online"><img alt="Website" src="https://img.shields.io/badge/live-anahit.online-b08d57?style=flat-square"></a>
  <a href="../../actions/workflows/site.yml"><img alt="Site build" src="https://img.shields.io/github/actions/workflow/status/darbin/anahit/site.yml?branch=main&style=flat-square&label=deploy"></a>
  <a href="LICENSE"><img alt="Code: MIT" src="https://img.shields.io/badge/code-MIT-3d3d3d?style=flat-square"></a>
  <a href="LICENSE-CONTENT.md"><img alt="Content: CC BY 4.0" src="https://img.shields.io/badge/models_%26_research-CC_BY_4.0-3d3d3d?style=flat-square"></a>
</p>

---

## The story

In the early 1870s, near the village of Sadak in present-day northeastern Türkiye, a farmer named Youssouf was digging an irrigation trench. About 60 cm down, his pickaxe struck metal. He uncovered a bronze head, broken at the neck, with a bronze left hand lying beside it. Between the fingers, the hand still grips a fold of cloth.

The head went to the British Museum in 1873 and the hand followed in 1875. In 1890, the Armenian scholar Ghevont Alishan published the face as **Anahit**, the goddess pre-Christian Armenians turned to for healing and fertility, and called the "Golden Mother". Since then, the face has appeared on Armenian stamps and banknotes. In 2025, the two fragments went on display together in Yerevan, and nearly 56,000 people came to see them.

**The rest of her has never been found.** For more than 150 years, Anahit has been a face without a body.

### What we are trying to achieve

- **Give the fragments their figure back.** We are building a complete, full-size bronze statue in 3D. It is fitted to photographs of the surviving head and hand, so every curl, eyelid and knuckle answers to the real bronze.
- **Be honest about what we know.** Only the head and left hand survive. The pose, the right hand, the dress, the eye inlays and the height are proposals, and the site's **Evidence** view colours them that way. The imagined sitter portraits and the Garni setting are labelled as imagination.
- **Keep everything open.** The models, the code, the photo comparisons and the measurements are all here. Anyone can check the work, challenge it, 3D-print it or put it in a classroom.
- **Improve it together.** A reconstruction gets better with more eyes: historians, archaeologists, sculptors, 3D artists and Armenian speakers. If you have a source, a sharper photograph or a better idea for the drapery, [join in](#contribute).

The identification of this bronze as Anahit is still debated. Some scholars read her as Aphrodite. This project presents the evidence on both sides and doesn't claim to settle it.

---

## What survives, and what is proposed

| | Status | Based on |
| --- | --- | --- |
| **Head**, 38.1 cm | Survives · [British Museum 1873,0820.1](https://www.britishmuseum.org/collection/object/G_1873-0820-1) | Fitted to five photographs: front, side, low angle, three-quarter and detail |
| **Left hand with cloth**, 29.21 cm | Survives · [British Museum 1875,1201.1](https://www.britishmuseum.org/collection/object/G_1875-1201-1) | 12 landmarks fitted to a museum view |
| **Eye inlays** | Conjecture | The sockets were made for inlays. Glass colour and iris are hypotheses |
| **Pose, right hand, feet, chiton and mantle** | Proposal | The cloth in her hand, and Knidian Aphrodite types as analogy |
| **Height** (2.32 m) and **polished alloy** | Proposal | Scale from the head; the finish is a hypothesis |
| **Sitter portraits and Garni setting** | Imagined | Generated images, labelled on the site. No evidence places the statue at Garni |

## Explore

<table>
  <tr>
    <td width="25%"><a href="https://anahit.online/?inspect=lips"><img src=".github/readme/mouth.jpg" alt="The reconstructed mouth"></a></td>
    <td width="25%"><a href="https://anahit.online/?inspect=left"><img src=".github/readme/grip.jpg" alt="The left hand gripping the cloth"></a></td>
    <td width="25%"><a href="https://anahit.online/?inspect=eyes"><img src=".github/readme/eyes.jpg" alt="The eyes with conjectural inlays"></a></td>
    <td width="25%"><a href="https://anahit.online/?inspect=portico"><img src=".github/readme/portico.jpg" alt="The figure among the columns of an imagined portico"></a></td>
  </tr>
  <tr>
    <td align="center"><a href="https://anahit.online/?inspect=lips">Lips</a></td>
    <td align="center"><a href="https://anahit.online/?inspect=left">Left hand</a></td>
    <td align="center"><a href="https://anahit.online/?inspect=eyes">Eyes</a></td>
    <td align="center"><a href="https://anahit.online/?inspect=portico">Portico</a></td>
  </tr>
</table>

Direct views: [whole figure](https://anahit.online/?inspect=figure) · [right hand](https://anahit.online/?inspect=right) · [face](https://anahit.online/?inspect=face) · [profile](https://anahit.online/?inspect=profile) · [hair](https://anahit.online/?inspect=hair) · [Garni](https://anahit.online/?inspect=garni) · [sitter](https://anahit.online/?inspect=sitter) · [photo comparisons](https://anahit.online/Face-match.html)

In the viewer, drag to rotate and scroll or pinch to zoom. **Surface** sets lighting, finish and eye inlays, **Making of** overlays the photographs, and **Evidence** colours what survives.

## How close is it?

The model (edition 19) is checked against the photographs. The table shows the mean absolute brightness difference, on a 0–255 scale, between each photograph and the render under the fitted camera and light. Lower is closer.

| Region or view | Difference |
| --- | ---: |
| Frontal face, 61,171 pixels | 11.62 |
| Mouth, 5,772 pixels | 15.93 |
| Three-quarter | 26.06 |
| Low angle | 29.09 |
| Detail | 30.70 |
| Side | 33.15 |

The 12 left-hand landmarks sit within 6.3 px RMS of the museum view. These photographs also guided the modelling, so agreement shows consistency, not proof of the unseen surfaces. Full method, numbers and sources: [**docs/research.md**](docs/research.md).

## Downloads

| File | Size | What it is |
| --- | --- | --- |
| [`site/assets/lite.glb`](site/assets/lite.glb) | 15 MB | Lightweight model, 728k triangles |
| [`site/assets/anahit.glb`](site/assets/anahit.glb) | 48 MB | Web model, 1.96M triangles |
| `Anahit.glb` in [releases](../../releases/latest) | 137 MB | Master model, 5.43M triangles, open eye sockets. Suitable for 3D printing |
| `Anahit.html` in [releases](../../releases/latest) | 34 MB | The complete site in a single file. Works offline, no server needed |

The viewer itself loads `lite-view.glb` and `anahit-view.glb`, compressed copies of the first two that some 3D programs cannot open. After changing a model, `npm run compact` rebuilds them.

All models are glTF binary (`.glb`). Open them in Blender or any glTF viewer, or drag them onto [gltf-viewer.donmccurdy.com](https://gltf-viewer.donmccurdy.com/).

## Repository map

```text
src/          website source: viewer, story, shading, Garni setting, comparison page
site/         built website, deployed to anahit.online (regenerate with `npm run build`)
tools/        geometry pipeline: sculpting, fitting, hands, drapery, rasterizer, checks
docs/         research notes, fitted cameras, measurements, image prompts
qa/           plates, renders, screenshots, earlier versions and browser tests
fonts/        Armenian, Roman and sans typefaces (SIL OFL)
worker/       Cloudflare Worker that serves the large model
```

Quick start: `npm ci && npm run build && npm run serve`, then open http://127.0.0.1:8000. More detail is in [CONTRIBUTING.md](CONTRIBUTING.md). See the [multi-angle review](docs/review.md) for geometry, viewer and film checks.

## Contribute

Anyone can propose a change. **New to git?** Follow [Contribute with Claude or Codex](docs/contribute-with-ai.md): paste one prompt and your AI assistant does the git steps for you.

Otherwise, fork the repository, make your change and open a pull request. Every pull request is checked automatically and reviewed by the maintainer. Once it's approved and merged, it goes live on [anahit.online](https://anahit.online) within minutes.

- **Found a source or an error?** [Open an evidence issue](../../issues/new?template=evidence.yml)
- **Have an idea?** [Suggest it](../../issues/new?template=idea.yml)
- **Something broken on the site?** [Report it](../../issues/new?template=site-problem.yml)

See [CONTRIBUTING.md](CONTRIBUTING.md) for the ground rules on evidence and licences.

## Sources

- British Museum: [head 1873,0820.1](https://www.britishmuseum.org/collection/object/G_1873-0820-1) · [left hand 1875,1201.1](https://www.britishmuseum.org/collection/object/G_1875-1201-1) · [on Google Arts & Culture](https://artsandculture.google.com/asset/bronze-head-of-a-goddess-probably-aphrodite/nQFiN_HgwxQc2A)
- [Acquisition history, *Journal of the History of Collections*](https://academic.oup.com/jhc/article/34/2/219/6356843) · [UCL transcription](https://discovery.ucl.ac.uk/id/eprint/10133622/1/Satala_Aphrodite.pdf#page=2)
- Anahit: [Encyclopaedia Iranica](https://www.iranicaonline.org/articles/armenia-iii/) · [History Museum of Armenia](https://historymuseum.am/event-item/96622/)
- Photographs: [Marco Prins, Livius](https://www.livius.org/pictures/turkey/sadak-satala/satala-anahita-aphrodite/) (CC0) · [Yerevantsi, Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Satala_Aphrodite) (CC BY 4.0)
- Technical analogies: [Getty bronze guidelines](https://www.getty.edu/publications/bronze-guidelines/visual-atlas/346/) · [The Met, *The Boxer*](https://www.metmuseum.org/exhibitions/listings/2013/the-boxer)

## Licence

Code: [MIT](LICENSE). Models, renders and research: [CC BY 4.0](LICENSE-CONTENT.md). Credit as *Anahit · open reconstruction by Rem Darbinyan and contributors, anahit.online*.<br>
Third-party photographs and fonts keep their own licences. See [LICENSE-CONTENT.md](LICENSE-CONTENT.md) and [site/NOTICE.txt](site/NOTICE.txt). No British Museum images are distributed.

<p align="center"><sub>Created by Rem Darbinyan · <a href="https://anahit.online">anahit.online</a></sub></p>
