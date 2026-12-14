# Computational studies and benchmarks

First identify the actual comparison: a prediction model, a simulation, a system under load or an implementation. For a model, a training procedure or a benchmark of model outputs, use the [machine learning guide](methods/machine-learning.md). If a paper makes both model and systems claims, apply both sets of checks to their respective results

## Compare systems or simulations

- For systems, match hardware, software versions, workload, concurrency, batch size, warm-up and cache state. If conditions differ, identify which comparison remains valid
- Report throughput, latency percentiles, failure rates and cost separately. Check whether throughput counts only completed, valid work. Higher throughput does not establish lower latency
- For simulation, state the assumptions, input ranges and sources of randomness. Check stability under credible changes to inputs and numerical settings. A result under simulated conditions needs independent evidence before you apply it to a real system

## Bound the conclusion

Record what a replication would need: exact artifact version, data split, configuration, evaluation code and compute. Separate available artifacts, a successful rerun on the same data and independent validation. Do not claim to have reproduced a result from a repository link

Example: an implementation completes more requests per second with larger batches but increases the time that each request waits. State the throughput gain at that batch size. Do not report it as a latency improvement
