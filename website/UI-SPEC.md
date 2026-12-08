# UI spec: SWIP and the twin network, read on one tree

## Audience and job

A reader who knows probabilistic logic programs, likely someone from the paper's own group. In under a minute they should see the question, what the paper showed, and what our small rerun of its benchmark found. In a few minutes they should be able to open one real query from our run, see where each method reads the evidence, compare the two answers, and download the case with its provenance.

## Direction

- Product: an independent check of single world intervention programs (SWIP) against the twin network on the paper's reachability benchmark.
- Character: exact, patient, drawn by hand.
- World: a drafting sheet for a logic circuit. Graph paper tint, pencil grey rules, one green drafting ink for the thing being compared.
- Signature: the paired-world tree. The same 10-node reachability tree is drawn twice, side by side: the factual world and the intervened world. The intervened node is cut in the right copy. Its descendants, the only nodes that can take a different value in the two worlds, carry a hatched fill. The evidence node is ringed in the world each method reads it in: the twin network in the factual copy, SWIP in the intervened copy.
- Layout archetype: a two-world drafting sheet split. Question and paper result on the left, the paired trees for one saved case on the right; the study, the application and the chart follow in one column.

## Type pairing

Hoefler Text for headings at weight 400 (macOS system font, Georgia fallback). Avenir Next for body text at 400 and 500 (system-ui fallback). Menlo for figures, atoms like r(7) and tabular numbers (ui-monospace fallback). Body 1.0625rem, line height 1.55. Scale 0.875, 1, 1.25, 1.75, 2.5rem.

## Palette with contrast

Light: paper #f7f5ef, ink #1d2420 (14.53:1), muted ink #4f5a54 (6.59:1), drafting green #0d775b (5.06:1, the accent), rule grey #7c8680 for lines (3.45:1); cards #ffffff, hover #ece9df (green on hover 4.54:1).
Dark: board #141a17, ink #e6ebe7 (14.62:1), muted #a9b4ae (8.26:1), green #4fc29c (8.01:1), rules #7f8b85 (4.99:1); cards #1d2521, hover #25302b.
Every pair is listed in palette.json and checked by the QA run. The accent marks only the evidence ring for the method being shown and the selected dot in the chart.

## Spacing

4px base; steps 0.25, 0.5, 0.75, 1, 1.5, 2, 3rem. Sections separated by 3rem and a hairline rule. All widths in rem, so 200% and 250% text reflows instead of clipping.

## Control states

Native select and radio controls, 44px minimum height. Focus: 3px solid ink outline, 2px offset. Hover: background step to #ece9df. Pressed: the radio shows its checked state; nothing scales. Disabled export never appears: export works for every case.

## Motion

One finite, user-started walk through the cases of the chosen stratum (one case per 900 ms, stops at the last case), with a Pause button. It pauses when the tab is hidden. Under reduced motion the Play button is hidden and the page is static. No load animations.

## Copy tone

Plain sentences with denominators. Every number on the page is a claim from claims.json, or a per-case value from the validated rows (rows.json, hash checked by build/project_data.py). Headings name the setting a claim belongs to (which stratum, which figure). The differing result sits in the study section, framed as a difference in setup.

## References and the decision each informed

1. The paper's Fig. 4 (reachability DAG): the tree drawing uses the same top-down layout and node labels r(x).
2. Pearl's twin network diagrams (Kiesel et al. 2023 use the same factual and counterfactual copy): the side-by-side pairing of the two worlds.
3. Richardson and Robins, single world intervention graphs: the split, cut node for the intervened atom.
4. Engineering drafting sheets: the graph paper tint and the single green ink.
5. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, no gradients, sentence case labels, tabular figures.
