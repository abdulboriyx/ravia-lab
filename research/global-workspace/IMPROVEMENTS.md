# Locally recurrent control, linear probes and held-out combinations

These are exploratory implementations of the three requested improvements. The earlier task test sets had already been examined, and the held-out-combination and probe analyses were not preregistered. They use synthetic symbolic features, not images or neural recordings.

## Four-model comparison

Model D has three separate recurrent processors. Each receives only its own two-feature input, maintains its own state through time, and drives only its own output; no processor can communicate with another. Its 291 trainable parameters match Model A's 291, while B and C have 299 and 290. Hidden widths and connection arrangements differ, so the 2 × 2 contrast is useful but does not isolate connectivity and recurrence perfectly from all other architectural differences.

All models were retrained from seeds 11, 22 and 33 with the same train/validation/test draws (101/201/301), 25 Adam epochs, learning rate 0.003, batch size 128, and matching batch orders. Each task has a separate model. Accuracies below were identical across all three seeds; the seeds share a test set and are not independent dataset replications.

| Task | A local | D local recurrent | B global | C global recurrent |
| --- | ---: | ---: | ---: | ---: |
| Shape | 100% | 100% | 100% | 100% |
| Shape–color XOR | 52.3% | 52.3% | 100% | 100% |
| Delayed shape recall | 49.7% | 100% | 49.7% | 100% |

Local recurrence alone supports the particular two-blank-step memory task; in this setup the local shape output cannot see color and thus cannot directly solve shape–color integration. This does not imply that global broadcasting is required for memory in general. Only output 1 is trained; other processor parameters can remain at random initialization, so probe results for them are not evidence of learned representations.

## Linear decoders

For **delayed-recall-trained models**, separate regularized logistic regression probes (scikit-learn, C=1) predict original shape, color and number from each processor's activations and, where present, the workspace, at each of three steps. Each probe is fit on 1,024 fresh random examples (seed 401) and scored on 1,024 different draws (seed 501). These draws are distinct from task training and evaluation draws, but the underlying eight symbolic combinations repeat. Probe training is separate from network training; it does not update the network. The probe's test set is the same across initialization seeds, and the regularization and probe family were not tuned.

At the final blank step, shape was linearly decoded at 100% for each of the three seeds from Model D's shape processor and from Model C's workspace. Model A's corresponding shape processor and Model B's workspace scored 51.3%, the fresh probe test-set shape majority rate. This demonstrates linear predictability under this probe, not all information present, causal broadcast, or what downstream modules actually use. The full per-seed, per-feature, per-module, per-time scores are in `improvements-results.json`. Task-untrained processors in Model D retained their own color and number in these runs even though they received no output loss; their recurrent weights were random, so this should not be attributed to learning.

## Previously unseen shape–color combinations

A separate toy integration task uses four symbolic scalar levels for shape and four for color, each encoded as `[value, value²]`; number is an irrelevant random binary feature. The binary label is XOR of the signs of the shape and color levels. Four of the 16 exact pairs (index pairs 0,0; 1,3; 2,0; 3,3, with levels −1, −0.35, 0.35, 1) are completely excluded from both task training and validation. A test verifies no pair overlap. All individual levels are observed during training; this is a **held-out recombination of known symbolic values**, not generalization to unseen objects, rendered shapes or colors. Train/validation/test draws use seeds 601/701/801 and sizes 3,072/1,024/2,048. Training settings match the other tasks. The holdout pattern creates a particular shifted distribution and affects local models' possible predictions.

Held-out test accuracy was 0% for A and D and 100% for B and C for each of three initializations. Zero for the local models is below chance, not a missing run: under this particular holdout, their learned shape-only correlations systematically reverse on held-out pairs. This is one hand-selected split and one simple rule; it does not rule out memorization in broader settings or establish broad flexible generalization.

## Reproduce

Requires Python, NumPy 2.3.5 and scikit-learn 1.7.2. From the repository root using the existing local environment:

```sh
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python -m unittest discover -s research/global-workspace -v
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python research/global-workspace/improvements.py
```

The full protocol and measurements, including validation accuracies, are recorded in `improvements-results.json`. Tests check Model D's isolation and state reset, finite-difference gradients, and disjoint train/test pairs. An existing Model C was reconstructed and its weights matched the earlier intervention hash after these changes. No human-data inference or biological claim follows from these results.
