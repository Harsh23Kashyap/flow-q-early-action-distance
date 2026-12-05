# Unslop review

Checklist: the Unslop signs list (references/signs.md) by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png and a crop of qa/screenshots/tablet-text-200.png (3 screenshots).

## Direction
- Product: a sealed short-run measurement of how close FQL and ReBRAC stay to the dataset actions, beside the paper's full-scale result.
- Character: exact, bench-like, unhurried.
- World: a lab bench with a 3x3 button puzzle; ink on notebook paper.
- Moment: the paired MSE rail, one row per seed pair.
- Signature: the action gap peg (hollow FQL peg, filled ReBRAC peg on one rail).

## Signs found and fixed
- Visuals: the first build drew the pegs inside an SVG stretched with preserveAspectRatio none, so the round pegs rendered as wide ellipses on the desktop screenshot. Fixed by drawing the rail, gap and pegs as positioned HTML elements, so pegs stay round at every width and text size.
- Components: in the enlarged-text crop the legend split the ReBRAC key dot from its label across two lines. Fixed by grouping each key with its label.
- QA, not an Unslop sign but found in the same pass: the hidden "Saved results loaded" status line was flagged as text squeezed into a narrow column at 200% and 250% text. It is now hidden with the hidden attribute after loading.

## Signs checked and not present
- Surfaces and color: no gradients, glows, blobs or neon borders. One neutral ramp tinted warm, one ink accent used for the primary actions, the selected seed and the FQL peg.
- Type: headings at weight 400, body 400 and 500, no uppercase tracked labels, no italic, figures in Menlo with tabular figures in one format (three decimals for MSE and L, four for the distillation term).
- Icons: no emoji, no icon set needed; the only mark is a flat 3x3 grid glyph in the masthead.
- Spacing: values on the 4px grid; rail rows share one height and one gap.
- Copy: no exclamation marks, no hype words, no greeting; labels have no trailing periods; every change names what it compares to (FQL over ReBRAC, L against the cut).
- Motion: no looping motion; the one playback is user-started, finite, pausable and hidden under reduced motion; hovers change color only.
- Template check: swapping in another product's name would not fit, since the headline, the rail and the evidence paths are specific to this study.

## Not checked
- A spoken screen-reader session and a usability test with people.
