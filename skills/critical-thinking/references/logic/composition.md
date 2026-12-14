# Composition

<!-- card-index: {"observation":"Each part has a property, so the whole must have it","order":70} -->

**Check** — Ask whether the property survives aggregation and interaction. Check resource contention, dependencies and the operation that combines the parts

**Example** — Each service meets a 100 ms latency target, so their serial pipeline meets that same target

**When the inference can hold** — Every input has a nonnegative cost, so their sum is nonnegative. The aggregation rule preserves the property

**Repair** — Compute or measure the joint result using the actual composition rule

Compare: [Division](division.md)

[Internet Encyclopedia of Philosophy: Fallacies](https://iep.utm.edu/fallacy/#Composition)
