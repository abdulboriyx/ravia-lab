import unittest
import numpy as np
from experiment import Network
from three_experiments import forward,loss_grad,make_data
from improvements import novel_data, HELD

class ImprovementsTests(unittest.TestCase):
    def test_local_recurrence_is_isolated_and_state_resets(self):
        m=Network('local_recurrent',11); x,_=make_data(13,20,'delayed_recall')
        first=forward(m,x)[0]; changed=x.copy(); changed[:,:,1:,:] += 17
        np.testing.assert_array_equal(first,forward(m,changed)[0])
        forward(m,make_data(20,17,'shape')[0])
        np.testing.assert_array_equal(first,forward(m,x)[0])
        self.assertEqual(m.count(),291)

    def test_gradients_for_local_recurrence(self):
        x,y=make_data(3,12,'delayed_recall'); m=Network('local_recurrent',11)
        _,g=loss_grad(m,x,y)
        for name,a in m.p.items():
            ix=(0,)*a.ndim; old=a[ix]
            a[ix]=old+1e-5; hi=loss_grad(m,x,y)[0]
            a[ix]=old-1e-5; lo=loss_grad(m,x,y)[0]
            a[ix]=old
            self.assertAlmostEqual(g[name][ix],(hi-lo)/2e-5,places=6,msg=name)

    def test_local_recurrent_static_api_gradient(self):
        x,_=make_data(8,10,'shape'); x=x[:,0]
        y=np.column_stack((x[:,0,1],x[:,1,1],x[:,2,1]))
        m=Network('local_recurrent',11); _,g=m.loss_grad(x,y)
        for name,a in m.p.items():
            ix=(0,)*a.ndim; old=a[ix]
            a[ix]=old+1e-5; hi=m.loss_grad(x,y)[0]
            a[ix]=old-1e-5; lo=m.loss_grad(x,y)[0]
            a[ix]=old
            self.assertAlmostEqual(g[name][ix],(hi-lo)/2e-5,places=6,msg=name)

    def test_unseen_pairs_do_not_overlap(self):
        _,_,train=novel_data(601,10000,False)
        _,_,test=novel_data(801,10000,True)
        self.assertFalse(set(map(tuple,train)) & set(map(tuple,test)))
        self.assertEqual(set(map(tuple,test)),HELD)

if __name__=='__main__': unittest.main()
