# Unslop review

Method: the signs list and passes of Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the built site. Screenshots come from the QA runner (`qa/screenshots/`). The stage ran in two sessions because expired credentials ended the first: the first session opened three crops of the full-page captures (review 1), and the second opened three composites made from the QA run 4 captures (review 2, composites in `private/qa-views/`).

## Direction

- Product: a local check of whether MORCELA's gain over SLOR holds inside minimal pairs, with the evidence behind each verdict.
- Character: patient, exact, marked up.
- World: a syntax seminar handout on grey paper, graphite ink and a sanguine marking pencil.
- Moment: the verdict chart, where the two scoring settings meet the sealed margin.
- Signature: glossed claims, each a numbered example with a gloss line for its evidence label and files, and the judgement asterisk only where the data rejected the sealed prediction.

## Review 1: desktop at 1440 wide (first screen, setting cards, top of the application)

Signs found and fixed:

1. Layout. The first screen cut the control claim (C7) at the 900px fold, because the question ran to three lines. Fix: the question may run to 26ch so it takes two lines, with tighter spacing above the findings. A probe after the fix puts the bottom of C7 at 889px.
2. Spacing and components. The three setting cards were equal width and stretched to equal height, leaving empty bands under the two short cards. Fix: the primary setting gets the wider column and cards align to the top.
3. Layout. The application ran to about 3,885px at desktop: every panel repeated its claim sentences and the chart sat far below. Fix: the verdict chart now comes first, and each panel folds its claim sentences into a disclosure, keeping the values, the verdict and the two claims that must be read beside the refuted verdict.
4. Copy. Automatic hyphenation split words in the reading column and inside file paths (a split in `.json`). Fix: hyphenation is manual on wide screens and automatic only below 40rem; file paths and code never hyphenate.
5. Color. The three masthead links carried accent underlines on the first screen. Fix: navigation links have no underline; the accent stays on the selected setting, the two actions, the margin and the selected row in the chart, and the asterisk.

From QA run 1 rather than a screenshot: at 250% text on a phone the page scrolled sideways (479px of scroll width against a 390px viewport) and text blocks were narrower than four times their font size (the runner lists the first 6, among them the question and the saved-case heading). Fix: edge and card padding stay between 16 and 24px at any text size, the question scales from 1.5rem, and headings may break a word that cannot fit a line.

## Review 2: enlarged text and the first screen, after the rebuild

QA run 3 still failed the same two checks because the runner serves `website/dist` and does not build it, so the review 1 fixes had never reached the served files. Run 4 rebuilt first and passed 41 of 41 checks; these views come from its captures.

1. Phone at 250% text (6 strips across the capture): one column and no squeezed blocks in the captured part. Automatic hyphenation breaks many lines at about three words a line; it stays, since without it a word like "acceptability" fills a line alone.
2. Tablet at 200% text (4 strips): one column, glossed claims and setting cards read in order. Sign found: the chart labels kept their default size (13 to 15 units in a drawing 720 units wide) while the text around them doubled. Fix: the drawing's minimum width is now 37.5rem, which is 600px at default text and 1,200px at 200%, so its labels grow with the text and the chart region scrolls sideways.
3. Desktop first screen (top 1,800px at 1440 wide): the question, what the paper showed and our result with its control (C1 and C7) sit above the fold, with the saved case beside them. No new signs. Balanced wrapping breaks the saved-case heading at the hyphen in "end-of-text"; left as is.

Headings: each of the 12 claim lists in `index.html` sits under a heading that names its own setting, and the refuted verdict (C5) sits in the same group of setting cards as C10 and C12.

Capture limit: `phone-text-250.png` (390 by 57,762px) and `tablet-text-200.png` (768 by 23,921px) repeat themselves every 16,384px past that height. In 11 of 11 sampled bands on the phone capture and 5 of 5 on the tablet capture, a band equals the band 16,384px below it. Only the first 16,384px of each file is a true picture of the page. The runner's overflow and squeeze checks read the whole page, and both passed.

Copy: a /humanizer pass in its document mode, done by hand over the 1,488 words of site copy and data labels, made 1 edit: a 33-word sentence under "What it set out to do" became two sentences. The humanizer's factcheck.py found every fact kept (before and after copies in `private/humanizer/`).

## Review 3: the verdict chart, after the final verification

Sign found by the final verification: the dashed margin lines at -0.04 and +0.04 ran through both row labels and through the values "+0.012 (-0.005 to 0.034)" and "+0.028 (0.012 to 0.047)". Fix: each row's label and value sit in a strip above that row's stretch of the band. The band, its dashed edges and the zero line are drawn per row, so every text box ends 4 units above the band, and the "margin 0.04" note moved to the foot of the last row, right of the +0.04 edge. The drawing is 192 units tall instead of 230.

Views opened (`private/review/chart-check/`): the chart region at desktop in light and dark, at phone width, at 200% text on a tablet and at 250% text on a phone (both ends of the scrolled region), and the chart crop of the QA run 6 desktop capture. A bounding-box check of every text element against every band, edge, zero line, interval, cap and point, and against the other text, found 0 overlaps in 5 of 5 views. QA run 6 passed 41 of 41 checks.

## Both reviews

Checked and not found: gradients, glows, colored shadows, gradient text, blobs, emoji, icon sets, uppercase tracked labels, italic emphasis, weights above 600, pills and badges, exclamation marks, trailing periods on labels and buttons, looping or bouncy motion, hover scale, animated layout properties, mixed number formats (figures are tabular, and each value keeps the precision its claim states).

Template check: with another product's name, the screen would not fit. The glossed claims, the asterisk and the margin chart belong to an acceptability study.
