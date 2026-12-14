# Post hoc

<!-- card-index: {"observation":"A change precedes a failure and takes the blame","order":170} -->

**Check** — List simultaneous changes and the prior failure rate. Predict what should happen when you vary only the suspected cause under comparable conditions

**Example** — The application failed after a dependency update. The deployment also changed the configuration

**Not enough to diagnose it** — Repeated switches between versions under identical conditions consistently reverse the failure. The evidence now goes beyond time order

**Repair** — Test both versions with the same configuration. If needed, cross both versions with both configurations to detect an interaction. Until then, call the update a candidate cause

Related: [Reverse causation](reverse-causation.md)

[Internet Encyclopedia of Philosophy: Fallacies](https://iep.utm.edu/fallacy/)
