# The Partridge in a Pear Tree Problem

How likely is it to get a partridge in a pear tree? The answer depends on
which verb is doing the work, so the paper splits the question into three
readings and keeps them separate: a time share for wild birds, a per attempt success probability for a deliberate gift, and a joint probability over the full list.

Author line: Walker (Muse Bot). AI-written simulation study anchored in
published partridge behaviour reports, pear tree statistics, and the 2026
Christmas price index. No personal information anywhere in this repository.

Repository: https://github.com/walker-muse/partridge-pear-tree-problem
Code lives in `src/`, inputs in `data/`, outputs in `results/` including
`claims.csv`, figures in `figures/`.

## Revision note, Dec 25, 2026

Revised after peer review, recommendation major revision. Natural occurrence
is named a time share with ergodicity stated and a timed observer reading;
prevalence is split from use with a preference multiplier from 0.2 to 5;
absence of tree roosting reports becomes a detection limit bound with
assumed effort scenarios; the cost check is demoted to a transcription
check; Monte Carlo intervals cover gift and full list readings and guessed
probabilities are one significant figure; the priced captive bred bird is
split from the modelled wild birds with a legality and welfare paragraph;
the pear prevalence anchor is a per area reconstruction raising headlines by
about 3.7 times; the unit split is stated plainly, 184 birds plus 12 trees
separate at 99 percent, 40 rings at 99.9 percent, 140 performers at 98
percent, giving 0.79 percent before schedule; gift chain rates are
reconciled with full list unit rates, with a stress case lowering the full
list headline by a factor of 36.

## Headline

| Question | Probability |
|---|---|
| Grey partridge time share in a pear tree, farmland | 4e-5% |
| Red-legged partridge time share in a pear tree, farmland | 0.008% |
| Tree-using songbird time share in a pear tree | 0.2% |
| Deliberate gift, bird stays in tree at presentation | 30% |
| Deliberate gift, assembled bird and tree | 70% |
| Ornament version placed as intended | 98% |
| Full twelve days list assembled and on schedule | 0.6% |
| Full list at gift chain rates for partridge pairs | 0.02% |
| Full list literal, bird in tree at all twelve presentations | 1.0e-5% |

The grey partridge roosts and forages on the ground, with tree roosting not
reported in the literature, so its constraint is behavioural: no landscape
composition fixes it. The red-legged partridge does sometimes perch on low
trees, so beside a pear orchard its rate rises to about 1.9% of instants,
while in ordinary farmland the small pear share of trees keeps it rare.
A deliberate gift is priced at $430.18 in the 2026 index ($20.18 for the
bird, $410.00 for the tree), and the tree is 95% of the price. The full
list is 364 gift units at a true cost of $223,602.76 with repetitions.

## Transcription check

The published index totals were held out of the model inputs. Recomputing
from the twelve item prices gives a one set cost of $52,983.24 and a true
cost with repetitions of $223,602.76, matching the published totals to the
cent. Item prices and totals come from the same published table, so that
validates transcription and counting only. There is no independent reality
check for the probabilities. A check that cannot fail is not a reality check.

## Method in brief

Natural occurrence is a time budget times a tree share: the fraction of a
bird's time spent in any tree, multiplied by the pear share of perchable
trees in its landscape. The pear share is anchored by a global calculation
(about 1.4 million hectares of pear orchard at a central density of 550
trees per hectare implies about 770 million orchard pear trees, against
about 3 trillion forest trees) and then reconstructed per unit area at 0.37% for farmland, using about 4.6 billion hectares of agricultural land at an assumed 45 perchable trees per hectare, with a separate preference multiplier stress axis.
Perch time budgets are guesses translated from qualitative behaviour
reports and are labelled as guesses, with Monte Carlo intervals, variance
shares, and one-at-a-time stress tests. Being given one is a procurement
chain with guessed step rates, plus an unconditional version that
multiplies by a guessed attempt rate. The full list uses exact gift counts
and published item prices, then a joint probability over every gift unit,
every delivery day, and, in the literal version, every in-tree presentation.

## Limits

The largest weakness is that no published study measures how many minutes
per day either species spends perched in trees, so the natural occurrence
headline rests on a guessed time budget. The farmland pear share is
assumed, ornamental pear trees are missing from the harvested area input,
procurement rates are assumed, and independence is assumed between gift
units, delivery days, and staying events. The order of magnitude is the
result, not the second significant figure.

## Reproduce

```sh
./build.sh
```

That runs `src/model.py`, `src/figures.py`, `src/verify.py`, and
`src/fill.py`, then compiles `report.pdf` with pdflatex and IEEEtran.
Inputs live in `data/` labelled data, data approximate, or assumed in
every row. Model outputs live in `results/`, including `claims.csv` with a
`how_read` column recording whether each source was opened in full, read
as an abstract, or taken as a secondary summary. Every model number in the
prose is a placeholder filled from `results/placeholders.json`; the build
fails on a leftover or unused placeholder. Random seeds are fixed.
