# Model C: reversible connection interventions

These exploratory interventions use the same three task definitions, data, training settings, and seeds as [the three experiments](THREE_EXPERIMENTS.md). Since the earlier scripts did not save model checkpoints, the models were **retrained deterministically** from the recorded seeds and settings; their intact held-out accuracies match the previously reported results. The test set has already been examined, so this is a post-hoc analysis rather than a fresh, independent confirmatory test. The three seeds share one test set.

For each trained model, with no retraining between measurements, we measured intact performance, changed one connection set, measured performance, restored the original weights and measured again. We checked the full weight hash and exact restored accuracy after each intervention. The two interventions were applied separately, starting from the restored model each time:

- **Disable workspace broadcast:** set the workspace-to-output head weight matrix to zero, retaining the output biases. In this architecture the workspace is the only path to the output: this disconnects all stimulus information from the scored output, not just information sharing among otherwise functional local processors.
- **Disable recurrence:** set the recurrent state-to-state matrix to zero, preserving input-to-workspace and workspace-to-output weights. The model still computes its workspace from the input at each time step. No intervention changes the task inputs.

The result is a causal intervention on these particular trained networks: it measures the effect of changing their connections without retraining. It does **not** establish what would happen if an architecture were trained from scratch without these connections, or imply a causal mechanism in the brain. Removing connections may shift the network to a state it did not encounter during training.

## Results

Per-output test accuracy; each range covers seeds 11, 22 and 33. Values in parentheses are the change from intact accuracy, in percentage points.

| Task | Intact | Broadcast disabled | Recurrence disabled | After each restoration |
| --- | ---: | ---: | ---: | ---: |
| Shape | 100% | 49.7% (−50.3) | 100% (0) | 100% |
| Shape–color integration | 100% | 47.7% (−52.3) | 47.7–86.5% (−52.3 to −13.5) | 100% |
| Delayed shape recall | 100% | 49.7% (−50.3) | 49.7–50.3% (−50.3 to −49.7) | 100% |

Disabling broadcast removes the output's sole information path, making its drop expected; it does not isolate the value of sharing from the value of having any output connection. Removing recurrence had no effect on shape identification with a continuously visible input, but reduced performance to approximately chance on delayed recall where the final inputs were blank. On integration, the drop varied substantially between random initializations; Model B's prior ability to solve that task means recurrence is not necessary for the task in general. These are small symbolic tasks with repeated possible input combinations, not evidence of consciousness or biological function.

Exact seed-level values, training configuration and weight hashes are in [intervention-results.json](intervention-results.json). Models are not saved as checkpoints; hashes refer to the deterministically reconstructed weights. To repeat with NumPy 2.3.5 from the repository root:

```sh
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python -m unittest discover -s research/global-workspace -v
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python research/global-workspace/interventions.py
```

The tests include checking that broadcast removal makes the output independent of inputs, that zero recurrence removes dependence on the prior stimulus when the final steps are blank, and that intervention weights and scores are restored.
