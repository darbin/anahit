# Sculpture review

Start each revision by comparing both hands at a common scale and the full silhouette from front, back, both profiles and both sides of each three-quarter view. Use the review sheets in `qa/screenshots/angles/` as the starting point. Repeat those views on the revised geometry before replacing the sheets or exporting the film.

## Measurements

After a geometry edit, run `npm run geometry`. For viewer changes, run `npm run build`. Run `npm test` against the resulting exports. The compiled rasterizer, all three model files, NumPy and Pillow must be available.

- The left-hand reference is the photo-fitted model. The reconstruction has no direct scan of either hand. A straight line from wrist to fingertip would shorten the curled fingers in the comparison.
- For each digit, follow a fixed guide through the free segment to the skin. Measure two perpendicular diameters at 56, 33.5 and 11.5 mm back from the tip along that guide. The ring finger turns into the cloth, so its larger diameter is aligned across the extended finger. The thumb uses a separate axis. The five guide lengths and 30 diameters constrain the fit.
- The tests repeat those measurements on the exported triangles with a tolerance of 0.01 mm. This is numerical consistency between meshes at those samples. The photographs do not supply that level of physical precision. The guide origins are chosen inside the free finger segments, so their lengths do not represent entire finger lengths.
- Check wrist and proximal finger spans, finger separation beyond the webs, closed edges, orientation, narrow triangles and cloth contact independently. Check the visible tips behind the gathered fold and the foot supports. See [the measurements](validation.txt).
- Check the two jaw profiles without the ringlets. The rasterizer compares adjacent samples on opposite sides of the joint and omits depth discontinuities. The 95th percentile angle between normals must be below 12° in both profiles at each density. Verify that each edge across the bottom of the chin has an oppositely oriented mate.
- Confirm the forehead curl tips and their contact with the head, then check the projected lip and jaw positions by replaying the transformations from the saved baselines. Compare the mouth with the same 5,772 photographic pixels. Check the corners and the depth of the bow in the oblique views too.

## Visual review

With Playwright Chromium and Chrome installed, run `npm run test:viewer`. The angle test produces twelve labelled sheets in the Playwright output directory. It uses an orthographic camera and the viewer's own materials. Each finish has 52 views. The test flags browser errors and blank frames. Inspect the results visually as well.

1. Trace the diagonal mantle from the waist through the left grip and down the skirt. Check the underside of the thumb and the backs of the curled fingers in all four mantle views. Compare the gesture with `site/assets/Sitter-full.png`.
2. Compare both hands in bronze and clay with the garment hidden. Follow the silhouette from elbow to wrist, across the knuckles and along each finger. Compare the size and curvature of the two hands in their different poses.
3. Examine the base of the thumb, web, joints, pad and nail from the back, palm, side and tip. Check the wireframe for compressed rings or folds. Restore the dress and look for intersections, hovering fingertips and broken shadows.
4. Inspect the full turn and close-ups of the arms, face, hair, neck, lower figure and feet. Recheck the photograph overlays when a surviving region changes. Verify the desktop and phone navigation in both languages. Test Surface with the panel open by default. Close and reopen the panel from the dock and sliders icon, then verify that the selected finish persists. Check that Surface remains inside the dock after rotating the screen.
5. Check the hand-to-head camera transition and both sitter images. After any film or model change, export with `OUTPUT=preview.mp4 npm run film` to a fresh path. Decode the complete video, inspect the chapter transitions, then replace the separate local MP4. Keep it outside the archive.

The [paired review](../Changes.html) uses the previous and current bronze sheets from the same cameras. The arrow keys move through 21 pairs. To refresh the proof after a visual review, copy the approved sheets from the angle test to `qa/screenshots/angles/` and run `node tools/detail-review.mjs`. The regular build also packs the approved sheets. The mantle views use `qa/history/drape-v18/` as their baseline. The other views use `qa/history/detail-v17/`.

For the vertical edition, use `OUTPUT=social-preview.mp4 npm run film:social`. Check each of the ten captions at phone size, particularly the fold in the left hand, the sitter transition and the closing address. Check the cover and post copy against the film. The opening text, scene captions and score are specific to this edition. The regular exhibition and the interactive viewer retain their original presentation.
