# Bayesian update

<!-- card-index: {"observation":"Does the new evidence change the odds between two hypotheses?","order":60} -->

**Procedure** — Set prior odds for two hypotheses. Divide the probability of the evidence under the first by its probability under the second. Multiply prior odds by that ratio

**Worked example** — Prior odds of 1:9 and a likelihood ratio of 3 give odds of 1:3. The new probability is 1 / (1 + 3), or 25%. If the evidence has the same positive probability under both hypotheses, the ratio is 1 and the odds stay at 1:9

**Limit** — Two articles based on one dataset do not provide two independent likelihood ratios. If evidence overlaps, condition the next update on what you already know

**Return** — Show where the inputs came from. If estimates lack support, describe the direction of change and compare plausible ranges

Compare: [Inverse probability](../numbers/inverse-probability.md)

[plato.stanford.edu](https://plato.stanford.edu/entries/bayes-theorem/)
