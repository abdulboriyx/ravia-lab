# Global Workspace: three small networks

This implements the three architectures requested in the diagram. Each of three processors receives its own two-number input and produces one output:

- **A, local:** separate processor and output head for each input; no cross-processor connections (291 parameters).
- **B, feedforward workspace:** three processors feed one shared, feedforward hidden workspace, which supplies all three heads (299 parameters).
- **C, recurrent workspace:** the same topology with a shared recurrent weight matrix, unrolled for three steps per example from a zero state (290 parameters). The same input is presented at each step; this is iterative processing, not a test of memory across separate observations.

All models use tanh hidden units and binary logistic outputs. Hidden widths are adjusted to make the total trainable parameter counts comparable, so their individual layer widths differ. This is an architectural example, not a biological model or evidence of consciousness.

## Reproduce

Requires Python and NumPy. From the repository root, using the existing research environment:

```sh
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python -m unittest discover -s research/global-workspace -v
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python research/global-workspace/experiment.py
```

The run in `results.json` used NumPy 2.3.5; floating-point results may vary with version and platform. All models receive the same fixed train (2,048 examples), validation (512), and test (2,048) splits; each seed uses the same batch order, optimizer (Adam), learning rate (0.003), batch size (128), and 25 epochs. Three initialization seeds are run with no early stopping or validation-based model selection. All three seeds share the same test set, so their scores are not independent test samples.

## Illustrative smoke comparison

The synthetic task asks each output whether the sum of its own processor's first input and the next processor's first input is positive. It is intentionally designed to require cross-processor information: a strictly local model cannot access the second input. Across seeds, held-out per-output accuracy ranges were:

| Architecture | Parameters | Test accuracy range |
| --- | ---: | ---: |
| Local | 291 | 75.4–75.7% |
| Feedforward workspace | 299 | 98.3–98.8% |
| Recurrent workspace | 290 | 98.2–99.0% |

The local model's approximately 75% result is consistent with the information available to it on this particular Gaussian task; the setup deliberately favors models that share information. Similar feedforward and recurrent scores do not establish a benefit from recurrence. These are exploratory software demonstrations, not preregistered estimates or evidence that either workspace model is generally superior. That first smoke comparison has no temporal memory challenge. A separate [three-experiment demonstration](THREE_EXPERIMENTS.md) adds a two-blank-step recall task. A subsequent [intervention study](INTERVENTIONS.md) tests reversible post-training connection removal. The demonstrations do not include uncertainty-guided observation, independent benchmark validation, or a brain-data comparison. The broader Info-access plan remains separate and unfinished.

Tests check cross-processor isolation and connectivity, parameter-count similarity, and numerical gradients including backpropagation through recurrence.

## Running from a fresh checkout

Create a Python 3.13 virtual environment, install `requirements.txt`, and use that environment's `python` in place of the machine-specific `research/info-access/.venv/bin/python` shown above. The plotting script uses Matplotlib from the active environment; `RAVIA_PLOT_DEPS` is unnecessary when it is installed there.

## Locally recurrent control and independent probes

A later [comparison](IMPROVEMENTS.md) adds a locally recurrent fourth model, linear probes and an exploratory held-out shape–color combination test. Reproduce it with the same Python environment after installing the updated `requirements.txt`:

```sh
OPENBLAS_NUM_THREADS=1 python research/global-workspace/improvements.py
```
