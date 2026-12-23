# Research notes

Edition 19 of the reconstruction. Explore it at [anahit.online](https://anahit.online), or download the models from the [releases](https://github.com/darbin/anahit/releases/latest). To rebuild or check the geometry, see [CONTRIBUTING.md](../CONTRIBUTING.md#working-locally).

## What to inspect

| Area | Image | Interactive view |
| --- | --- | --- |
| Jaw and neck | [Both profiles and underside](../qa/screenshots/angles/portrait-bronze.jpg) | [Inspect the neck](https://anahit.online/?inspect=neck) |
| Forehead | [Curls](../qa/plates/Tendrils.png) · [Clay](../qa/screenshots/angles/portrait-clay.jpg) | [Rotate the curls](https://anahit.online/?inspect=curls) |
| Right hand | [Resting hand](../qa/plates/RestingHand.png) · [Thumb and fingers in profile](../qa/plates/HandProfile.png) | [Rotate the hand](https://anahit.online/?inspect=right) · [Wireframe](https://anahit.online/?inspect=right&wire) |
| Left hand | [Grip](../qa/plates/Grip.png) · [Reverse](../qa/plates/GripReturn.png) | [Inspect the grip](https://anahit.online/?inspect=left) · [Compare versions](https://anahit.online/Face-match.html#gesture) |
| Mouth | [Front](../qa/plates/Mouth.png) · [Turn](../qa/plates/MouthTurn.png) | [Orbit the lips](https://anahit.online/?inspect=lips) · [Compare the casts](https://anahit.online/Face-match.html#mouth) |
| Eyes | [With inlays](../qa/screenshots/portrait/eyes.png) · [Without](../qa/screenshots/portrait/hollow.png) | [Eye study](https://anahit.online/?inspect=eyes) |
| Whole figure | [Three views at the same scale](../qa/plates/Whole.png) · [Bronze](../qa/plates/Bronze.png) | [Museum](https://anahit.online/?inspect=figure) |
| Garni | [Terrace](../qa/screenshots/portrait/garni.png) · [Portico](../qa/screenshots/portrait/portico.png) | [Temple](https://anahit.online/?inspect=garni) · [Among the columns](https://anahit.online/?inspect=portico) |
| Imagined sitter | [Portrait](../site/assets/Sitter.png) · [Standing pose](../site/assets/Sitter-full.png) | [Portrait gallery](https://anahit.online/?inspect=sitter) |

The right arm uses one connected surface through the wrist, thumb web and all five fingertips. The right fingers follow the sizes of the fitted left fingers. The base of the right thumb sits closer to the wrist. The web opens away from the index finger and the pad turns down toward the fold. The left fingers curl at different heights around a compressed fold. The lower edge of that fold turns inward to keep the fingertips visible from the back. The upper lip has a fuller bow and the opening tapers at both corners. The two forehead curls follow separate curves from the parting to their tips. The cheek and neck share a rounded transition, with the small ringlets seated on its surface. The eye inserts sit beneath the two original lid openings. Each has a curved glass bed, an iris and a pupil. The aged fragment view keeps the sockets open.

## The left hand and mantle

The [sitter portrait](../site/assets/Sitter-full.png) guided the gesture in edition 19. The left hand gathers the waist wrap at the hip. Its pleats open beside the long skirt. The surviving fold establishes that the hand held cloth. The connection to the dress is an artistic interpretation.

[Before and after](../qa/screenshots/Mantle.jpg) · [Four angles](../qa/plates/Mantle.png)

## Review from multiple angles

Compare the same-scale hand studies in [bronze](../qa/screenshots/angles/hands-bronze.jpg), [clay](../qa/screenshots/angles/hands-clay.jpg) and [wireframe](../qa/screenshots/angles/hands-wire.jpg). Inspect the [thumb from four directions](../qa/screenshots/angles/detail-bronze.jpg), [the web and joints](../qa/screenshots/angles/detail-wire.jpg) and [the full orbit and proportions](../qa/screenshots/angles/figure-bronze.jpg). The [review procedure](review.md) describes how the measurements and renders are repeated.

## What is known

The [head](https://www.britishmuseum.org/collection/object/G_1873-0820-1) and [left hand](https://www.britishmuseum.org/collection/object/G_1875-1201-1) provide the physical evidence. The pose, right hand, feet, dress, eye colours and polished alloy are proposals. The original appearance and the identity of any sitter are unknown. The two images imagine an adult woman posing in the dress and mantle. Both are still images. The bronze remains fully three-dimensional.

The [Garni terrace](../site/assets/Garni.png) is an illustrated backdrop set around a level stone pavement, so the ground and the view stay in place as the visitor turns. The paving near the figure is drawn by the viewer, and the [view behind the visitor](../site/assets/Garni-around.jpg) is assembled from pieces of the same illustration, so it does not show the real surroundings of the temple. The portico adds three-dimensional columns, paving, a doorway and an overhead structure. Both settings are artistic installations. There is no claim that the bronze stood at Garni. The architectural references include the [UNESCO description](https://whc.unesco.org/en/tentativelists/6808/) and a [photograph of the temple](https://commons.wikimedia.org/wiki/File:Garni_temple_2021_drone.jpg). The three images were created with built-in ImageGen. See the [prompts and references](sitter-prompts.md).

## Agreement with the photographs

The [saved comparisons](portrait.json) use absolute brightness differences on a 0–255 scale. A lower value means a closer match under the fitted camera and light. All three editions use the same photographic regions. These photographs also guided the reconstruction, so agreement cannot establish the shape of unseen surfaces.

| Region or view | Edition 15 | Edition 17 | Editions 18 and 19 |
| --- | ---: | ---: | ---: |
| Mouth, 5,772 pixels | 16.520 | 14.109 | 15.929 |
| Frontal face, 61,171 pixels | 11.640 | 11.428 | 11.616 |
| Eyes, empty sockets | 10.814 | 10.814 | 10.814 |
| Hair | 22.849 | 22.849 | 22.853 |
| Side | 33.269 | 33.200 | 33.152 |
| Low angle | 28.912 | 29.011 | 29.094 |
| Three-quarter | 25.970 | 26.039 | 26.060 |
| Detail | 30.718 | 30.746 | 30.695 |

The fuller mouth gives a larger brightness difference than [edition 17](../qa/history/detail-v17/portrait.json) and a smaller one than edition 15. The side and detail views improve slightly. The low and three-quarter views have slightly larger differences. The calibrated face test runs before the final jaw transition, underside closure and bronze shading. Check the finished surfaces in the [viewer comparisons](review.md).

The 12 left-hand landmarks moved from 7.651 to 6.287 pixels RMS in the [web camera fit](registration.json). The two [eye openings](apertures.json) together differ from the traced frontal mask at six of 2,203 pixels in the union. This test measures the rims only. The optional inserts are conjectural. The [nose comparison](https://anahit.online/Face-match.html#profile) uses edition 14 and the [coiffure comparison](https://anahit.online/Face-match.html#hair) uses edition 13. **Previous version** in the main study uses edition 15.

The [geometry checks](validation.txt) measure 35 dimensions for each pair of hands in all three exports. The web wrists span 87.45 and 87.56 mm at the sampled locations. The four fingers span 106.08 and 106.34 mm. Each web fingertip has a sample within 0.09 mm of the cloth along the view axis. None of 69,872 overlapping front samples place fabric in front of the hand. These local checks cannot establish clearance over every triangle. The fitted left fingers and held fold move together. Across the three exports, samples of the wrap inside the hanging pleats span at least 4.42 cm at each of the three tested heights.

Across the head and neck boundary, the 95th percentile of the angle between adjacent surface normals fell from 91.92° to 3.55° on one profile and from 79.89° to 4.52° on the other in the web model. The two surfaces retain separate identities in the evidence view. The underside of the chin is closed at every edge of the bottom ring.

## Evidence and sources to carry forward

- [British Museum head 1873,0820.1](https://www.britishmuseum.org/collection/object/G_1873-0820-1) gives 38.10 × 29 × 26.50 cm and first century BCE. [Left hand 1875,1201.1](https://www.britishmuseum.org/collection/object/G_1875-1201-1) gives 29.21 cm and 200–100 BCE. Use the hand's own record despite a conflicting cross-reference in the head entry. Keep the differing dates visible. [UCL transcription](https://discovery.ucl.ac.uk/id/eprint/10133622/1/Satala_Aphrodite.pdf#page=2) also records the identifiers.
- [Marco Prins, Livius](https://www.livius.org/pictures/turkey/sadak-satala/satala-anahita-aphrodite/) supplies the CC0 reference. No British Museum photo files are bundled. The museum points were read from 1680 × 954 screen views with different browser chrome heights. Consult the actual galleries before relabelling or adding correspondences. [Commons images and drawings](https://commons.wikimedia.org/wiki/Category:Satala_Aphrodite) provide context.
- The additional views are by Yerevantsi, CC BY 4.0. [Low angle](https://commons.wikimedia.org/wiki/File:Satala_Aphrodite_Yerevan_2025.2.jpg), [three-quarter](https://commons.wikimedia.org/wiki/File:Satala_Aphrodite_Yerevan_2025.jpg), [side](https://commons.wikimedia.org/wiki/File:Satala_Aphrodite_Yerevan_2025.5.jpg) and [close-up](https://commons.wikimedia.org/wiki/File:Satala_Aphrodite_Yerevan_2025.7.jpg) were reduced and re-encoded for local inspection. [Attribution and modifications](../site/NOTICE.txt) · [licence](https://creativecommons.org/licenses/by/4.0/).
- [British Museum on Arts & Culture](https://artsandculture.google.com/asset/bronze-head-of-a-goddess-probably-aphrodite/nQFiN_HgwxQc2A) supports discussion of inlaid eyes, possible copper lips and a Knidian interpretation. The glass colour and polished bronze finish are hypotheses. [Acquisition history](https://academic.oup.com/jhc/article/34/2/219/6356843) discusses the find, damage and collecting history. [Related UCL record](https://discovery.ucl.ac.uk/id/eprint/10198245/) was only available in limited form.
- [Iranica](https://www.iranicaonline.org/articles/armenia-iii/) and the [History Museum of Armenia](https://historymuseum.am/event-item/96622/) contextualize Anahit. The identification of this particular object remains disputed. [Met bronze comparison](https://www.metmuseum.org/exhibitions/listings/2013/the-boxer) and [Getty bronze guidelines](https://www.getty.edu/publications/bronze-guidelines/visual-atlas/346/) are technical analogies. [Wikipedia](https://en.wikipedia.org/wiki/Satala_Aphrodite) was a starting point.
