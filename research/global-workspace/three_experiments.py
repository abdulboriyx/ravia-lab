#!/usr/bin/env python3
"""Synthetic shape, integration and delayed-memory comparisons."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
from experiment import Network

TASKS = ('shape', 'integration', 'delayed_recall')
KINDS = ('local', 'feedforward', 'recurrent')


def make_data(seed, n, task):
    rng = np.random.default_rng(seed)
    shape = rng.integers(0, 2, n)   # 0 circle; 1 square
    color = rng.integers(0, 2, n)   # 0 red; 1 blue
    number = rng.integers(0, 2, n)  # 0 or 1, irrelevant to the labels
    values = np.stack((shape, color, number), axis=1)
    x = np.eye(2)[values]  # symbolic categorical features, not rendered images
    sequence = np.repeat(x[:, None], 3, axis=1)
    if task == 'delayed_recall': sequence[:, 1:] = 0
    if task not in TASKS: raise ValueError(task)
    target = np.logical_xor(shape, color).astype(float) if task == 'integration' else shape.astype(float)
    return sequence, target


def forward(model, seq):
    # Reset state for every independent example/batch. Model A/B have no temporal memory.
    processors, states = [], []
    prev = None
    for t in range(seq.shape[1]):
        drive_local = np.einsum('bpi,pih->bph', seq[:, t], model.p['processor']) + model.p['processor_bias']
        if model.kind == 'local_recurrent' and processors:
            drive_local += np.einsum('bph,phk->bpk', processors[-1], model.p['local_recurrent'])
        p = np.tanh(drive_local)
        processors.append(p)
        if model.kind not in ('local', 'local_recurrent'):
            drive = p.reshape(len(seq), -1) @ model.p['workspace'] + model.p['workspace_bias']
            if model.kind == 'recurrent':
                if prev is None: prev = np.zeros_like(drive)
                drive = drive + prev @ model.p['recurrent']
            prev = np.tanh(drive)
            states.append(prev)
    feature = processors[-1][:, 0] if model.kind in ('local', 'local_recurrent') else states[-1]
    logit = feature @ model.p['head'][0] + model.p['head_bias'][0]
    return logit, (processors, states)


def loss_grad(model, seq, y):
    logit, (processors, states) = forward(model, seq)
    loss = np.mean(np.logaddexp(0, logit) - y*logit)
    dl = (1/(1+np.exp(-logit)) - y) / len(y)
    g = {k: np.zeros_like(v) for k, v in model.p.items()}
    g['head_bias'][0] = dl.sum()
    feature = processors[-1][:, 0] if model.kind in ('local', 'local_recurrent') else states[-1]
    g['head'][0] = dl @ feature
    if model.kind in ('local', 'local_recurrent'):
        dp = np.zeros_like(processors[-1]); dp[:, 0, :] = dl[:, None] * model.p['head'][0]
        steps = range(len(processors)-1, -1, -1) if model.kind == 'local_recurrent' else [len(processors)-1]
        for t in steps:
            dz = dp * (1-processors[t]**2)
            g['processor'] += np.einsum('bpi,bph->pih', seq[:, t], dz)
            g['processor_bias'] += dz.sum(axis=0)
            if model.kind == 'local_recurrent':
                prev = processors[t-1] if t else np.zeros_like(processors[t])
                g['local_recurrent'] += np.einsum('bph,bpk->phk', prev, dz)
                dp = np.einsum('bpk,phk->bph', dz, model.p['local_recurrent'])
    else:
        ds = dl[:, None] * model.p['head'][0]
        steps = range(len(states)-1, -1, -1) if model.kind == 'recurrent' else [len(states)-1]
        for t in steps:
            dz = ds * (1-states[t]**2)
            flat = processors[t].reshape(len(seq), -1)
            g['workspace'] += flat.T @ dz
            g['workspace_bias'] += dz.sum(axis=0)
            dp = (dz @ model.p['workspace'].T).reshape(processors[t].shape)
            dp *= (1-processors[t]**2)
            g['processor'] += np.einsum('bpi,bph->pih', seq[:, t], dp)
            g['processor_bias'] += dp.sum(axis=0)
            if model.kind == 'recurrent':
                old = states[t-1] if t else np.zeros_like(states[t])
                g['recurrent'] += old.T @ dz
                ds = dz @ model.p['recurrent'].T
    return float(loss), g


def fit(model, x, y, seed, epochs, batch_size, lr):
    rng = np.random.default_rng(seed + 1000)
    m = {k: np.zeros_like(v) for k,v in model.p.items()}
    v = {k: np.zeros_like(v) for k,v in model.p.items()}
    step = 0
    for _ in range(epochs):
        order = rng.permutation(len(x))
        for start in range(0, len(x), batch_size):
            ids = order[start:start+batch_size]
            _, grads = loss_grad(model, x[ids], y[ids])
            step += 1
            for k in model.p:
                m[k] = .9*m[k]+.1*grads[k]
                v[k] = .999*v[k]+.001*grads[k]**2
                model.p[k] -= lr*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)


def score(model, x, y): return float(np.mean((forward(model,x)[0] >= 0) == y))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epochs', type=int, default=25)
    parser.add_argument('--batch-size', type=int, default=128)
    parser.add_argument('--learning-rate', type=float, default=.003)
    parser.add_argument('--seeds', type=int, nargs='+', default=[11,22,33])
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('three-experiments-results.json'))
    a = parser.parse_args()
    result = {'stimuli': 'symbolic one-hot shape (circle/square), color (red/blue), number (0/1); not rendered images',
              'data_seeds': {'train':101, 'validation':201, 'test':301},
              'split_sizes': {'train':2048, 'validation':512, 'test':2048},
              'training': {'epochs':a.epochs,'batch_size':a.batch_size,'optimizer':'Adam','learning_rate':a.learning_rate,'model_seeds':a.seeds},
              'timing': '3 steps; first two tasks repeat stimulus each step; delayed recall uses stimulus then two blank steps; score output 1 at final step',
              'results': {}}
    for task in TASKS:
        splits = [make_data(seed,n,task) for seed,n in [(101,2048),(201,512),(301,2048)]]
        x,y = splits[0]; vx,vy = splits[1]; tx,ty = splits[2]
        entry = {'test_positive_rate':float(ty.mean()), 'runs':{}}
        for seed in a.seeds:
            entry['runs'][str(seed)] = {}
            for kind in KINDS:
                model = Network(kind,seed)
                fit(model,x,y,seed,a.epochs,a.batch_size,a.learning_rate)
                entry['runs'][str(seed)][kind] = {'parameters':model.count(), 'validation_accuracy':score(model,vx,vy), 'test_accuracy':score(model,tx,ty)}
        result['results'][task] = entry
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
