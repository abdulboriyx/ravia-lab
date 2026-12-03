#!/usr/bin/env python3
"""Post-training, reversible interventions on model C's workspace and recurrence."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from experiment import Network
from three_experiments import TASKS, make_data, fit, score


def weights_hash(model):
    h = hashlib.sha256()
    for name in sorted(model.p):
        arr = np.ascontiguousarray(model.p[name])
        h.update(name.encode()); h.update(str(arr.shape).encode()); h.update(arr.tobytes())
    return h.hexdigest()


def evaluate_interventions(model, x, y):
    """Zero the workspace-to-output weights or recurrent weights, one at a time.

    The network has no local-to-output bypass. Therefore disabling broadcast
    disconnects *all* sample-dependent information from the only scored output.
    Each intervention is restored immediately, including on exceptions.
    """
    if model.kind != 'recurrent': raise ValueError('Interventions require model C')
    baseline_hash = weights_hash(model)
    baseline = score(model, x, y)
    outputs = {'intact_accuracy': baseline, 'weights_sha256': baseline_hash, 'interventions': {}}
    for name, parameter in [('disable_broadcast', 'head'), ('disable_recurrence', 'recurrent')]:
        original = model.p[parameter].copy()
        try:
            model.p[parameter].fill(0)
            intervened = score(model, x, y)
        finally:
            model.p[parameter][...] = original
        restored = score(model, x, y)
        restored_hash = weights_hash(model)
        if restored_hash != baseline_hash or restored != baseline:
            raise RuntimeError(f'Failed to restore {name}')
        outputs['interventions'][name] = {'accuracy': intervened, 'change_percentage_points': 100*(intervened-baseline),
                                         'restored_accuracy': restored, 'restored_weights_sha256': restored_hash}
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epochs', type=int, default=25)
    parser.add_argument('--batch-size', type=int, default=128)
    parser.add_argument('--learning-rate', type=float, default=.003)
    parser.add_argument('--seeds', type=int, nargs='+', default=[11,22,33])
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('intervention-results.json'))
    a = parser.parse_args()
    result = {'scope': 'Exploratory, post-hoc paired intervention on previously inspected held-out data. No retraining during interventions.',
              'training': {'epochs':a.epochs,'batch_size':a.batch_size,'optimizer':'Adam','learning_rate':a.learning_rate,'model_seeds':a.seeds,'train_data_seed':101},
              'evaluation': {'test_data_seed':301,'examples':2048,'output':'first binary output'},
              'definitions': {'disable_broadcast':'zero all workspace-to-output head weights; output biases retained',
                              'disable_recurrence':'zero recurrent state-to-state matrix; input-to-workspace and workspace-to-output unchanged'},
              'results':{}}
    for task in TASKS:
        x,y = make_data(101,2048,task)
        tx,ty = make_data(301,2048,task)
        result['results'][task] = {}
        for seed in a.seeds:
            model=Network('recurrent',seed)
            fit(model,x,y,seed,a.epochs,a.batch_size,a.learning_rate)
            result['results'][task][str(seed)] = evaluate_interventions(model,tx,ty)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
