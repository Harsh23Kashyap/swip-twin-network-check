# Unslop review

Review list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (signs.md, every group).

## Direction

- Product: an independent check of SWIP against the twin network on the paper's reachability benchmark, with a viewer for each saved query.
- Character: exact, patient, drawn by hand.
- World: a drafting sheet for a logic circuit; graph paper tint, pencil rules, one green ink.

## Screens looked at

3 screenshots from the second QA run, opened as images: desktop home (top 1400 px), desktop home (lower part with the viewer, chart and disclosures) and phone at 250% text (top 2400 px). The final QA run came after the fixes below; its screenshots were not opened again because the stage allows 3.

## Signs found and fixed

- Visuals: both tree drawings were clipped at the bottom, hiding the extra nodes and the goal node. The drawing height now follows the deepest node.
- Layout: the per-case values wrapped mid-number (0.5 over 382) in a squeezed second column. Values now sit under their labels in one column.
- Layout: the chart's row label "evidence below the intervention" was cut off on the left. Row labels are now "below" and "not below", and the caption names each row's stratum.
- Type: the 250% phone text check found the world labels inside the drawing squeezed to a few characters. They moved out of the drawing into one text line under it.
- Layout shift: the page shifted on load (CLS 1 in the localhost lab run). The question and summary are now in the static page, the status line no longer takes space, and the footer appears with the content.

## Signs checked and not present

No gradients, glows, blobs or glass surfaces; one accent (#0d775b), used for the evidence ring, the selected dot, links and the export button. Headings at weight 400, sentence case labels, no wide tracking, tabular figures for probabilities. No emoji or icons; the drawing key uses the same marks as the drawing. One primary action on the first screen. No load animation; the only motion is the user-started, finite step-through, hidden under reduced motion.

## Left as is

- The graph paper background is a hairline grid at about 10% opacity, part of the drafting-sheet direction.
- Body text hyphenates at 250% on a phone (base.css sets hyphens auto for paragraphs); it reads, so it stays.
