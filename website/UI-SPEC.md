# UI spec: early action distance in Flow Q-Learning

## Audience and job
A robot-learning researcher, or the paper's authors, with five minutes. They need to see, in this order: the question, what the paper showed, what was run here and how far it got, and one seed pair they can open and check. The job of the page is to let them pick a seed pair, read its two distances to the dataset actions, compare it with another pair, and export a record that a bundled checker accepts.

## Direction
- Product: a small, sealed measurement of how close two offline RL actors stay to the dataset actions after 2,000 steps, set beside the paper's full-scale result.
- Character: exact, bench-like, unhurried.
- World: a lab bench with a 3x3 button puzzle and a robot arm; ink on squared notebook paper; measurement pegs on a rail.
- Moment: the paired MSE rail, one row per seed, the only place with rich marks.
- Signature: the action gap peg. FQL is a hollow peg, ReBRAC a filled peg, on one MSE rail per pair. It appears in the chart and as the legend key, nowhere else.

## Type pairing
Didot for the two or three large headings only (2rem and up, weight 400). Seravek for text and controls at 1rem to 1.125rem, weights 400 and 500. Menlo for seeds, MSE values, L and file paths, with tabular figures. All are macOS system faces with fallbacks (Georgia, system-ui, ui-monospace), so nothing is downloaded.

## Palette with contrast
Neutral ramp tinted slightly warm, like notebook paper. Accent is a deep ink blue, #0f0f89, used for the primary button, the selected seed and the FQL peg. Every pair is in palette.json and checked by `prt contrast`: light text 15.7 to 1, light accent text 13.28 to 1, dark accent #aeb0ff 9.22 to 1, rail lines 4.5 to 1 (light) and 4.97 to 1 (dark).

## Spacing
4px grid. Page edge 24px (phone 16px), section gap 48px, inside a panel 20px, rows in the rail 44px tall with 8px between. Panels radius 12px, controls 8px.

## Layout archetype
Lab bench split. The first screen has the question and the finding on the left and one saved pair (seed 1) on the right, with one action ("Inspect a seed pair"). Below: the paper half (what it set out to do, the method in plain terms, what it reported), then our half (what was run, the result with its control, the application), then disclosures for methods and limits, evidence, sources and licenses. Every heading names its own setting: 1,000,000 steps for the paper, 2,000 steps for this study.

## Signature visualisation
The paired MSE rail: five rows, one per seed pair. Each row has a hollow ink peg at FQL's validation action MSE and a filled graphite peg at ReBRAC's, joined by a thin line whose length is the gap. Values sit in a mono column at the right of each row. The selected seed's row gets a surface step and the accent ring. This is the one measured chart on the page.

## Control states
Seed buttons (radio group): rest with a hairline border, hover with a surface step, selected with the accent fill and white text, focus with a 3px ring. Compare select: native select, 44px tall. Play and Pause share one button whose label names the next action. Export is the primary button. Every control is at least 44px.

## Motion
One finite playback: "Step through seeds" moves the selection from seed 1 to seed 5 once, at 900ms a step, then stops. It is user-started, has Pause, pauses when the tab is hidden, and is hidden under reduced motion (the static rail already shows all five). Hover changes color only, 120ms ease-out.

## Copy tone
Plain sentences with denominators. Sentence case, no trailing periods on labels, no exclamation marks. The paper's number and ours never share a heading.

## References used
- Edward Tufte, dot-dash and slope plots in "The Visual Display of Quantitative Information": informed the paired peg row instead of side-by-side bars.
- OGBench puzzle-3x3 environment renders (github.com/seohongpark/ogbench): informed the 3x3 notebook-grid world and the ink accent.
- Lab notebook pages with squared paper: informed the warm neutral ramp and the mono value column.
- Unslop signs list by Damir Sokolovsky (CC BY 4.0): informed the audit and the quiet chrome.
