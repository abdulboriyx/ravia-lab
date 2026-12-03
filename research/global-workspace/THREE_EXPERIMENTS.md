# Three synthetic experiments

This is a small exploratory demonstration of the three models in `experiment.py`, using newly defined symbolic stimuli and a separate training run for each task. It does not use human or animal data.

## Stimuli and tasks

Each example has three processor-specific, two-element, one-hot inputs. Processor 1 receives shape (circle or square), processor 2 receives color (red or blue), and processor 3 receives a numerical value (0 or 1). These are **symbolic features, not rendered pictures**. The number is an independently sampled nuisance feature; none of the three tasks requires reading it. Output 1 is the only output supervised in these experiments; the other output heads remain in the parameter counts but receive zero gradient.

1. **Local processing:** output whether the shape is square. The same full stimulus is supplied during all three time steps.
2. **Integration:** output the exclusive-or of the shape and color bits. The same full stimulus is supplied during all three time steps. Local output 1 cannot observe color, whereas both shared-workspace models can.
3. **Delayed recall:** show all features on the first step and replace every processor's input with zeros on the next two steps. Output the original shape after the second blank step. Each example's recurrent state is initialized to zero; neither nonrecurrent model has access to a saved input, and only the recurrent model carries a state between steps.

All models process the same sequences, but the nonrecurrent models only have their current input available at the final step. Thus the recall test deliberately compares a model with memory to two models without it. The recurrent model performs one update per step, including blank steps, rather than repeatedly receiving the original stimulus. These are independent task-specific fits, not a single multitask model.

## Protocol

For every task use independently generated train/validation/test sets of 2,048/512/2,048 examples (data seeds 101/201/301). Use initialization seeds 11, 22, and 33; the same seed has the same batch permutation in every model and task. Fit 25 epochs with Adam, a learning rate of 0.003 and batch size 128, without early stopping or model selection. The three seeds reuse the same data and test set, so they measure initialization variation, not independent dataset replications. Models have 291, 299, and 290 total parameters, respectively; individual hidden widths differ to keep totals close. Record binary accuracy on output 1 at the final step. This analysis and its test outcomes are exploratory and were not preregistered.

Reproduce from the repository root with NumPy 2.3.5:

```sh
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python -m unittest discover -s research/global-workspace -v
OPENBLAS_NUM_THREADS=1 research/info-access/.venv/bin/python research/global-workspace/three_experiments.py
```

Raw outcomes, data seeds and training configuration are in `three-experiments-results.json`.

## Held-out results

All three seeds produced the same scores, shown as percentages:

| Task | A: local | B: feedforward workspace | C: recurrent workspace |
| --- | ---: | ---: | ---: |
| Shape | 100.0 | 100.0 | 100.0 |
| Shape–color XOR | 52.3 | 100.0 | 100.0 |
| Delayed shape recall | 49.7 | 49.7 | 100.0 |

The test set has 52.3% positive examples for integration and 50.3% positive examples for shape/recall. The local integration result matches the integration test-set majority-class accuracy; the nonrecurrent recall results correspond to predicting the negative class for all examples. Recurrent recall performance here is consistent with storing one binary feature through two blank steps. The tests verify blanking, state reset, nonrecurrent independence from past stimuli, and numerical gradients through the recurrent sequence.

## Interpretation and limits

These results check that the code behaves as expected under deliberately chosen access and memory constraints. Shape and color are simple categorical labels; there are only eight possible input combinations, all of which can recur across splits. The test set therefore tests new draws of known combinations, not generalization to new shapes, colors, numerical values, or visual images. Perfect accuracy on these tasks should not be read as a meaningful estimate of general intelligence, a general benefit of recurrence, evidence of a biological workspace, or evidence of consciousness. The use of XOR and removing all information before recall make the constraints explicit, but also make the outcomes largely predictable from the architecture. A subsequent [post-training intervention study](INTERVENTIONS.md) disables recurrence and broadcast separately. No matched non-workspace recurrent baseline, longer delays, distractors, robustness tests, or independent benchmark validation has been performed.
