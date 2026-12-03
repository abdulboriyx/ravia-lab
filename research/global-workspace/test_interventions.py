import unittest
import numpy as np
from experiment import Network
from three_experiments import make_data, score
from interventions import evaluate_interventions, weights_hash

class InterventionTests(unittest.TestCase):
    def test_reversible_and_isolated(self):
        x,y=make_data(4,40,'delayed_recall')
        model=Network('recurrent',11)
        before={k:v.copy() for k,v in model.p.items()}
        baseline=score(model,x,y)
        result=evaluate_interventions(model,x,y)
        self.assertEqual(result['intact_accuracy'],baseline)
        self.assertEqual(result['weights_sha256'],weights_hash(model))
        for values in result['interventions'].values():
            self.assertEqual(values['restored_accuracy'],baseline)
            self.assertEqual(values['restored_weights_sha256'],result['weights_sha256'])
        for name in before: np.testing.assert_array_equal(before[name],model.p[name])

    def test_broadcast_is_completely_removed(self):
        from three_experiments import forward
        x,_=make_data(4,40,'shape')
        model=Network('recurrent',11)
        model.p['head'].fill(0)
        logits,_=forward(model,x)
        np.testing.assert_allclose(logits,np.repeat(model.p['head_bias'][0],len(x)))

    def test_zero_recurrence_removes_past_input_dependence(self):
        from three_experiments import forward
        x,_=make_data(4,40,'delayed_recall')
        model=Network('recurrent',11)
        model.p['recurrent'].fill(0)
        logits,_=forward(model,x)
        np.testing.assert_allclose(logits,np.repeat(logits[0],len(x)),atol=1e-12)

if __name__ == '__main__': unittest.main()
