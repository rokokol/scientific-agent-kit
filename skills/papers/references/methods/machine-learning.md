# Machine learning evaluations

Name what the score measures and what the authors want it to establish. Separate performance on the stated evaluation from performance in a new setting, a causal explanation, or proof of benefit to users

## Trace the data and model choices

- Record dataset versions, provenance, exclusions and how the authors obtained labels. Check rights when data access affects reproduction. Match the split unit to the claim: patient, speaker, document family, site or time
- Look for overlap and near duplicates across splits. For forecasts, check that each input was available at prediction time. Keep unknown pretraining contamination distinct from confirmed overlap
- Check whether the authors fit preprocessing and feature selection inside the training portion of each split. Ask whether they used validation rather than test results to choose models, prompts, thresholds or checkpoints. Repeated leaderboard feedback can make a nominal test set part of development

## Compare the measured systems

- Check baseline strength and whether both sides had comparable data, tuning, compute, prompts, tool access and scoring rules. An ablation can help isolate a component. If architecture and budget both changed, attribute only the full comparison
- Inspect denominators, missing outputs, aggregation and relevant slices. A micro-average can hide poor results for small groups. For speech, check language, speaker overlap, noise, normalization and how the authors aggregate word errors
- Separate variation across seeds from uncertainty across evaluation units. For shared items, inspect paired results and account for related items. Follow the [quantitative checks](../statistics.md) for effects and uncertainty
- For model judges, check answer order, identity masking, prompt dependence, preference for length and agreement with independent human ratings. A judge's preference is not direct evidence of correctness or human preference

## Bound the conclusion

For risk predictions, separate discrimination from calibration. Check performance at thresholds relevant to the intended decision. External validation needs independent data that match the claimed shift in setting, time or population. Improved prediction alone does not show that use of the model benefits users

Use the [NeurIPS paper checklist](https://neurips.cc/public/guides/PaperChecklist) for experimental disclosure and [scikit-learn guidance](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) for leakage mechanisms. For model judges, see [measured judge biases](https://arxiv.org/html/2306.05685). For healthcare prediction use [TRIPOD+AI](https://www.tripod-statement.org/) for reporting and [PROBAST+AI](https://www.probast.org/) for appraisal

## Examples and limits

- A random split of speech clips puts the same speakers in both sets. The score may answer a within-speaker question. It does not estimate performance on new speakers
- A model ranks patients well but predicts a 20% event probability in a group where 5% have the event. Good discrimination does not make the reported probabilities reliable
- An architecture wins after its authors double the training budget. The score supports the measured configuration. Request a matched-budget comparison before attributing the gain to architecture
