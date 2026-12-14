# Observational and quasi-experimental studies

Name the actual comparison, source population and observation window. Decide whether the result describes, predicts or estimates a causal effect. An adjusted association is not a causal estimate unless the design and assumptions support that interpretation

## Match the checks to the design

| Design | Check |
|---|---|
| Cohort | Align eligibility, exposure assignment or classification, and start of follow-up with the intended comparison. Check exposure changes, reverse causation, outcome measurement and loss to follow-up |
| Case-control | Check that controls represent the source population under the stated sampling scheme. Compare exposure ascertainment and account for matching. Sample case fractions do not estimate population risks |
| Cross-sectional survey | Check the sampling frame, recruitment, nonresponse, weights, wording and date of measurement. A single snapshot rarely establishes temporal order. A convenience sample does not establish population prevalence |

Use [JBI](https://jbi.global/critical-appraisal-tools) for design-specific appraisal instruments. Use [STROBE](https://www.strobe-statement.org/) for epidemiology reporting and [AAPOR](https://aapor.org/standards-and-ethics/transparency-initiative/) for survey disclosures

## Nonrandomized interventions

- Specify the [target trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC4832051/): eligibility, strategies, assignment, start and duration of follow-up, outcome, causal contrast and analysis. Identify which features the data cannot emulate
- Justify adjustment variables by their causal role, not their statistical association alone. A prior cause of treatment and outcome may confound the estimate. A mediator or a common effect of two variables can distort the intended contrast if you adjust for it
- For a difference-in-differences design, identify the comparison group and the parallel-trends assumption. Check changes in group composition, anticipation and concurrent events. Similar prior trends do not prove [parallel trends after treatment](https://bcallaway11.github.io/did/articles/pre-testing.html)
- For [regression discontinuity](https://rdpackages.github.io/references/Cattaneo-Idrobo-Titiunik_2020_CUP.pdf), check sorting near the cutoff and other changes at the same cutoff. State why outcomes without the intervention should vary smoothly near it. Limit the conclusion to the local contrast
- For interrupted time series, inspect the pre-intervention trend, seasonality and serial dependence. Check concurrent changes and whether an unaffected series supports the counterfactual. Two measurements do not identify a trend

For nonrandomized healthcare interventions use [ROBINS-I](https://www.riskofbias.info/welcome/home) where its design and version apply. See [Cochrane guidance on studies outside the main tool's scope](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-25)

**Example** — An analysis starts follow-up at hospital discharge and labels people as treated if they fill a prescription within 30 days. Those who fill it must survive until the fill. Do not credit that prior time to treatment. Check whether the analysis aligns time zero or explicitly emulates strategies with a treatment window

## Diagnostic accuracy

Use [QUADAS-3](https://www.bristol.ac.uk/population-health-sciences/projects/quadas/quadas-3/) for risk of bias and applicability of specific accuracy estimates. Use [STARD](https://pmc.ncbi.nlm.nih.gov/articles/PMC4623764/) for reporting. Check how participants entered the study, the intended setting, the threshold, the reference standard and the time between tests. Ask whether assessors knew the other test result and whether the same reference standard verified negative and positive results

**Boundary** — Sensitivity and specificity do not give the probability of disease after a positive result without prevalence in the intended setting. Accuracy does not show that use of the test improves outcomes. For a fitted prediction model also check [model validation](machine-learning.md)
