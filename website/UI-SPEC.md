# UI spec: ordering minimal pairs

Written before the markup. The site reports one paper and one local study of it; every number comes from `claims.json`.

## Audience and job

Readers: people who work on language model evaluation and psycholinguistics, starting with the paper's authors and their lab, and an admissions reader with five minutes. Job: in one visit, learn what the paper set out to show and how it measured it, see what this study reproduced and how close it came, then check one verdict against its evidence and take that evidence away as a file that a checker accepts.

## Direction

- Product: a local check of whether MORCELA's gain over SLOR holds inside minimal pairs, and the evidence behind each verdict.
- Character: patient, exact, marked up.
- World: a syntax seminar handout. Numbered examples down a reading column, a gloss line under each example, and the judgement asterisk a linguist puts before a sentence speakers reject. A sanguine marking pencil on grey paper.
- Moment: the verdict chart, where the two scoring settings meet the sealed margin.
- Signature: glossed claims. Each claim is set as a numbered example; its gloss line carries the evidence label and the result file it comes from. The judgement asterisk appears only on the sealed prediction in the setting where the data rejected it.

## Type pairing

- Charis SIL (SIL International, OFL 1.1) for headings and reading text. It was drawn for linguistic typesetting, keeps a low stroke contrast at small sizes, and reads as a handout rather than a magazine. Weight 400 only; hierarchy comes from size.
- Source Sans 3 (Adobe, OFL 1.1) for controls, labels, the chart and every figure, with tabular numerals, weights 400 and 600.
- Scale on a 1.25 ratio from 1rem: 0.8, 0.875, 1, 1.25, 1.563, 1.953, 2.441rem. Reading measure capped at 68ch. Body line height 1.6, headings 1.2.

## Palette and contrast

Cool grey paper, graphite ink, one sanguine accent. Accent `#895042` was claimed in the design registry first. Ratios are from `python3 -m prt contrast website/palette.json`, which checks every pair in `palette.json`.

| Role | Light | Dark | Ratio on page (light, dark) |
|---|---|---|---|
| Page | `#f4f4f0` | `#1a1b1e` | |
| Raised surface | `#fbfbf8` | `#232529` | |
| Text | `#24272c` | `#e8e6e1` | 13.59, 13.81 |
| Secondary text | `#474c54` | `#c6c4be` | 7.84, 9.87 |
| Muted text | `#5b6068` | `#aaa8a2` | 5.74, 7.24 |
| Accent ink | `#895042` | `#e2a392` | 5.79, 8.11 |
| Chart and rule lines | `#767b83` | `#8d8b86` | 3.86, 5.06 (non-text, needs 3.0) |
| Selected case tint | `#efe4e0` | `#3a2c28` | accent on tint 5.12 in light |

The accent marks the selected case, the primary action, the margin in the chart and the asterisk. Nothing else gets colour. Borders are the text colour at low opacity and are decorative; every line that carries meaning uses the chart line colour.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a glossed claim 4; between claims 16; between sections 64. Controls at least 44px tall. Cards share one padding of 24.

## Layout archetype

Seminar handout. One reading column for prose, with a left gutter for example numbers. The first screen is an asymmetric split: question, the paper's result and our finding with its control on the left; a saved case card with one action on the right. Then the paper's half (what it set out to do, the method in plain terms, what we reproduced), then ours (prediction, result per setting, control, checks, limits), then the application: a setting list beside an evidence inspector, with the verdict chart under them at full width. Disclosures hold the long material. At 200% and 250% text every row stacks into one column.

## Signature visualisation

The verdict chart is drawn from the decision rule the study sealed. One horizontal axis: MORCELA minus SLOR in the share of pairs ordered correctly. A band marks the 0.04 margin on each side of zero. Each scoring setting at Pythia 410M is one row: a point for the difference and a line for its 95% interval. A row whose interval sits inside the band reads "supported"; a row whose interval clears zero and passes the band reads "refuted" and carries the asterisk. The selected setting is drawn in the accent, the other in graphite. It is the only chart on the page.

## Control states

- Setting buttons: idle (surface, hairline), hover (surface step, under fine pointers only), focus (3px accent ring), selected (tint, accent left rule, `aria-pressed="true"`).
- Compare select: native select, 44px, focus ring.
- Export button: accent fill, white text; disabled never used; after export a status line names the file.
- Playback: Play, Pause, Reset. State text reads playing, paused or done. Hidden under reduced motion, where all three steps show at once.
- Data: loading line with `aria-busy`, an explained error with Retry, and corrupt or missing data reach the same error.

## Motion

Only the walk through the decision rule moves: three steps, 1.6 seconds apart, started by the visitor, pausable, stopped when the tab is hidden, skipped under reduced motion. Transitions are opacity and colour, 160ms ease-out. Nothing loops.

## Copy tone

Plain and specific, numbers with their denominators, sentence case, no exclamation marks, no labels ending in periods. Claim sentences are quoted from `claims.json` as written. The refuted verdict is always shown beside the BOS-free result and the note on how the primary setting was chosen.

## References used

1. The paper, arXiv 2411.02528v3 (Figure 2 and Table 2): decided that the reproduction is shown as our value beside the reported value, row by row, as Table 2 sets it out.
2. The Leipzig Glossing Rules (Max Planck Institute for Evolutionary Anthropology): decided the glossed claim layout, an example line with a smaller aligned gloss line beneath it.
3. Lakens, "Equivalence Tests: A Practical Primer" (Social Psychological and Personality Science, 2017): decided to draw the margin as bounds on both sides of zero and judge each interval against them, instead of a bar chart of accuracies.
4. Charis SIL from SIL International: decided the reading face, chosen for linguistic text.
5. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): decided the restraint rules, one accent used in a few places, sentence case labels, no glows or gradients, tabular figures, and the final sign review.
