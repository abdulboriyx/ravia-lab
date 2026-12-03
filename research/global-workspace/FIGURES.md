# Global Workspace figures

These figures use the exploratory synthetic experiments and the previously examined test set. They are plots of **our model measurements**, not neuroscience measurements or evidence of consciousness. The figures are available as PNG and editable SVG in `figures/`; numerical data for the first two are in `figures/figure-data.json`, and intervention values are in `intervention-results.json`.

1. **Activation heatmap:** For the delayed-recall model with initialization seed 11, each cell is the mean activation for square trials minus the mean for circle trials, for a workspace unit at a sequence step. The same 2,048 test examples are used throughout. This is a difference in unit activation, not a direct measurement of information or biological activity. Unit ordering and signs are arbitrary, so units from independently initialized models are not averaged together.
2. **Persistence curve:** The existing, final-step-trained output head is applied to each of the three time steps, once with recurrence intact and once with the recurrent matrix zeroed. Thick lines are averages of three initializations, thin lines show individual initializations. The first step contains the stimulus and the next two have blank input. Intermediate outputs were not supervised and may invert even when the state contains shape information; consequently this is a **readout-accuracy curve**, not a direct measure of all information held in the workspace. The reference line is 50%; the test-set majority rate is approximately 50.3%. All seeds share the same test examples.
3. **Ablation results:** Bars show the mean held-out accuracy for each task and intervention; dots show each of three seeds. The broadcast intervention zeroes the output head's workspace weights and therefore disconnects the model's sole output path. This is not a selective test of sharing while preserving local output. The recurrent weights are restored between tests.

The script reconstructs each delayed-recall model with the original NumPy version and parameters, compares its weight hash to the intervention record, and checks both final-step accuracy values against that record before plotting. It does not train a time-specific decoding probe, evaluate new held-out data, or perform longer delays.

To reproduce, use NumPy 2.3.5 and Matplotlib 3.11.2 in a Python environment. With the temporary Matplotlib installation used for this run:

```sh
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/ravia-matplotlib RAVIA_PLOT_DEPS=/private/tmp/ravia-visualization-deps research/info-access/.venv/bin/python research/global-workspace/visualize_results.py
```

The temporary dependency folder may be removed by the operating system; for future use, install Matplotlib in the chosen Python environment and omit `RAVIA_PLOT_DEPS`. Different numerical libraries or platforms can produce different hashes and stop reconstruction; this guard prevents silently plotting an unmatched trained model.
