import unittest
import numpy as np
from experiment import Network, make_data


class ModelTests(unittest.TestCase):
    def test_gradients(self):
        x, y = make_data(4, 5)
        for kind in ('local', 'feedforward', 'recurrent'):
            model = Network(kind, 9)
            _, grads = model.loss_grad(x, y)
            for name, value in model.p.items():
                index = tuple(0 for _ in value.shape)
                old = value[index]
                value[index] = old + 1e-5
                plus = model.loss_grad(x, y)[0]
                value[index] = old - 1e-5
                minus = model.loss_grad(x, y)[0]
                value[index] = old
                self.assertAlmostEqual(grads[name][index], (plus-minus)/2e-5, places=6, msg=f'{kind} {name}')

    def test_local_information_cannot_reach_another_output(self):
        model = Network('local', 1)
        x, _ = make_data(2, 8)
        first = model.forward(x)[0]
        x[:, 1] += 100
        second = model.forward(x)[0]
        np.testing.assert_array_equal(first[:, 0], second[:, 0])
        np.testing.assert_array_equal(first[:, 2], second[:, 2])
        self.assertFalse(np.allclose(first[:, 1], second[:, 1]))

    def test_shared_workspace_connects_input_to_other_outputs(self):
        x, _ = make_data(2, 8)
        for kind in ('feedforward', 'recurrent'):
            model = Network(kind, 1)
            first = model.forward(x)[0]
            altered = x.copy(); altered[:, 1] += 1
            second = model.forward(altered)[0]
            self.assertFalse(np.allclose(first[:, 0], second[:, 0]))
            self.assertFalse(np.allclose(first[:, 2], second[:, 2]))

    def test_parameter_counts_are_comparable(self):
        counts = [Network(kind, 1).count() for kind in ('local', 'feedforward', 'recurrent')]
        self.assertLess(max(counts) / min(counts), 1.05)

if __name__ == '__main__': unittest.main()
