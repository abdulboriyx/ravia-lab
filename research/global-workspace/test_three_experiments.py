import unittest
import numpy as np
from experiment import Network
from three_experiments import make_data, forward, loss_grad


class ThreeExperimentTests(unittest.TestCase):
    def test_stimuli_and_labels(self):
        for task in ('shape','integration','delayed_recall'):
            x,y = make_data(123,100,task)
            shape = x[:,0,0,1].astype(int)
            color = x[:,0,1,1].astype(int)
            expected = np.bitwise_xor(shape,color) if task == 'integration' else shape
            np.testing.assert_array_equal(y,expected)
            self.assertTrue(np.all(x[:,1:] == 0) if task == 'delayed_recall' else np.array_equal(x[:,0],x[:,2]))

    def test_delayed_nonrecurrent_outputs_cannot_depend_on_removed_stimulus(self):
        x,_ = make_data(4,64,'delayed_recall')
        for kind in ('local','feedforward'):
            predictions,_ = forward(Network(kind,3),x)
            np.testing.assert_allclose(predictions, np.repeat(predictions[0],len(x)), atol=1e-12)
        recurrent,_ = forward(Network('recurrent',3),x)
        self.assertGreater(np.ptp(recurrent),1e-4)

    def test_gradient_with_blank_steps(self):
        x,y = make_data(9,7,'delayed_recall')
        for kind in ('local','feedforward','recurrent'):
            model = Network(kind,3)
            _,grads = loss_grad(model,x,y)
            for name,value in model.p.items():
                ix = tuple(0 for _ in value.shape)
                old = value[ix]
                value[ix] = old + 1e-5; plus = loss_grad(model,x,y)[0]
                value[ix] = old - 1e-5; minus = loss_grad(model,x,y)[0]
                value[ix] = old
                self.assertAlmostEqual(grads[name][ix],(plus-minus)/2e-5,places=6,msg=f'{kind}: {name}')

    def test_recurrent_state_resets_between_calls(self):
        model = Network('recurrent',3)
        x,_ = make_data(2,5,'delayed_recall')
        before = forward(model,x)[0]
        forward(model,make_data(9,7,'delayed_recall')[0])
        np.testing.assert_array_equal(before,forward(model,x)[0])

if __name__ == '__main__': unittest.main()
