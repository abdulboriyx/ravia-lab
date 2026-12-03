#!/usr/bin/env python3
"""Three small workspace architectures on a synthetic cross-processor task."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np


class Network:
    def __init__(self, kind: str, seed: int):
        self.kind = kind
        rng = np.random.default_rng(seed)
        h, w = {"local": (24, 0), "local_recurrent": (8, 0), "feedforward": (8, 8), "recurrent": (7, 7)}[kind]
        self.p = {}
        def weight(name, shape, fan): self.p[name] = rng.normal(0, 1 / np.sqrt(fan), shape)
        def bias(name, shape): self.p[name] = np.zeros(shape)
        weight("processor", (3, 2, h), 2); bias("processor_bias", (3, h))
        if kind in ("local", "local_recurrent"):
            if kind == "local_recurrent": weight("local_recurrent", (3, h, h), h)
            weight("head", (3, h), h)
        else:
            weight("workspace", (3*h, w), 3*h); bias("workspace_bias", (w,))
            if kind == "recurrent": weight("recurrent", (w, w), w)
            weight("head", (3, w), w)
        bias("head_bias", (3,))

    def forward(self, x):
        if self.kind == 'local_recurrent':
            states = []
            for _ in range(3):
                drive = np.einsum('bpi,pih->bph', x, self.p['processor']) + self.p['processor_bias']
                if states: drive += np.einsum('bph,phk->bpk', states[-1], self.p['local_recurrent'])
                states.append(np.tanh(drive))
            logits = np.einsum('bph,ph->bp', states[-1], self.p['head']) + self.p['head_bias']
            return logits, (x, states[-1], states)
        p = np.tanh(np.einsum('bpi,pih->bph', x, self.p['processor']) + self.p['processor_bias'])
        if self.kind == 'local':
            logits = np.einsum('bph,ph->bp', p, self.p['head']) + self.p['head_bias']
            return logits, (x, p, None)
        flat = p.reshape(len(x), -1)
        drive = flat @ self.p['workspace'] + self.p['workspace_bias']
        states = []
        previous = np.zeros_like(drive)
        for _ in range(3 if self.kind == 'recurrent' else 1):
            state = np.tanh(drive + (previous @ self.p['recurrent'] if self.kind == 'recurrent' else 0))
            states.append(state); previous = state
        logits = previous @ self.p['head'].T + self.p['head_bias']
        return logits, (x, p, states)

    def loss_grad(self, x, y):
        logits, (x, p, states) = self.forward(x)
        loss = np.mean(np.logaddexp(0, logits) - y * logits)
        d = (1 / (1 + np.exp(-logits)) - y) / y.size
        grad = {}
        grad['head_bias'] = d.sum(axis=0)
        if self.kind == 'local_recurrent':
            grad['head'] = np.einsum('bp,bph->ph', d, p)
            grad['processor'] = np.zeros_like(self.p['processor'])
            grad['processor_bias'] = np.zeros_like(self.p['processor_bias'])
            grad['local_recurrent'] = np.zeros_like(self.p['local_recurrent'])
            dp = d[:, :, None] * self.p['head'][None, :, :]
            for t in reversed(range(len(states))):
                dz = dp * (1 - states[t] ** 2)
                grad['processor'] += np.einsum('bpi,bph->pih', x, dz)
                grad['processor_bias'] += dz.sum(axis=0)
                previous = states[t-1] if t else np.zeros_like(states[t])
                grad['local_recurrent'] += np.einsum('bph,bpk->phk', previous, dz)
                dp = np.einsum('bpk,phk->bph', dz, self.p['local_recurrent'])
            return float(loss), grad
        if self.kind == 'local':
            grad['head'] = np.einsum('bp,bph->ph', d, p)
            dp = d[:, :, None] * self.p['head'][None, :, :]
        else:
            grad['head'] = d.T @ states[-1]
            ds = d @ self.p['head']
            dd = np.zeros_like(ds)
            if self.kind == 'recurrent': grad['recurrent'] = np.zeros_like(self.p['recurrent'])
            for t in reversed(range(len(states))):
                dz = ds * (1 - states[t] ** 2)
                dd += dz
                if self.kind == 'recurrent':
                    prev = states[t - 1] if t else np.zeros_like(states[t])
                    grad['recurrent'] += prev.T @ dz
                    ds = dz @ self.p['recurrent'].T
            flat = p.reshape(len(x), -1)
            grad['workspace'] = flat.T @ dd
            grad['workspace_bias'] = dd.sum(axis=0)
            dp = (dd @ self.p['workspace'].T).reshape(p.shape)
        dz = dp * (1 - p ** 2)
        grad['processor'] = np.einsum('bpi,bph->pih', x, dz)
        grad['processor_bias'] = dz.sum(axis=0)
        return float(loss), grad

    def count(self): return sum(v.size for v in self.p.values())


def make_data(seed, n):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 3, 2))
    # Each target depends equally on its own first feature and the next processor's.
    y = (x[:, :, 0] + np.roll(x[:, :, 0], -1, axis=1) > 0).astype(float)
    return x, y


def accuracy(model, x, y):
    logits, _ = model.forward(x)
    return float(np.mean((logits >= 0) == y))


def run(seed, epochs, batch_size, lr):
    train_x, train_y = make_data(100, 2048)
    val_x, val_y = make_data(200, 512)
    test_x, test_y = make_data(300, 2048)
    results = {}
    # A separate generator supplies identical batch orders to each architecture.
    for kind in ('local', 'feedforward', 'recurrent'):
        model = Network(kind, seed)
        rng = np.random.default_rng(seed + 1000)
        m = {k: np.zeros_like(v) for k, v in model.p.items()}
        v = {k: np.zeros_like(vv) for k, vv in model.p.items()}
        step = 0
        for _ in range(epochs):
            order = rng.permutation(len(train_x))
            for start in range(0, len(order), batch_size):
                ids = order[start:start+batch_size]
                _, grads = model.loss_grad(train_x[ids], train_y[ids])
                step += 1
                for k in model.p:
                    m[k] = .9*m[k] + .1*grads[k]
                    v[k] = .999*v[k] + .001*grads[k]**2
                    model.p[k] -= lr*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8)
        results[kind] = {'parameters': model.count(), 'validation_accuracy': accuracy(model, val_x, val_y),
                         'test_accuracy': accuracy(model, test_x, test_y)}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--epochs', type=int, default=25)
    parser.add_argument('--batch-size', type=int, default=128)
    parser.add_argument('--learning-rate', type=float, default=.003)
    parser.add_argument('--seeds', type=int, nargs='+', default=[11, 22, 33])
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('results.json'))
    args = parser.parse_args()
    result = {'task': 'synthetic cross-processor sign classification; three binary outputs',
              'data_seeds': {'train': 100, 'validation': 200, 'test': 300},
              'split_sizes': {'train': 2048, 'validation': 512, 'test': 2048},
              'training': {'epochs': args.epochs, 'batch_size': args.batch_size, 'optimizer': 'Adam',
                           'learning_rate': args.learning_rate, 'model_seeds': args.seeds},
              'recurrent_steps': 3, 'results': {str(s): run(s,args.epochs,args.batch_size,args.learning_rate) for s in args.seeds}}
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
