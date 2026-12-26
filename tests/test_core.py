import unittest
import numpy as np
from quayveil.yard import last_tick,budget,generate,trucks,resolve,labels
from quayveil.decision import accept,reason
from quayveil.learn import grad,fit,fwd
class Core(unittest.TestCase):
 def test_timing(self):
    self.assertAlmostEqual(budget(6,4),.4)
    self.assertEqual(last_tick(6,4),8)
    self.assertEqual(last_tick(5.999,4),7)
    self.assertEqual(last_tick(1,4),-1)
    with self.assertRaises(ValueError):last_tick(5,0)
    self.assertTrue(accept(400.,400,True))
    self.assertFalse(accept(400.001,400,True))
    self.assertFalse(accept(0.,-50,True))
 def test_cases(self):
    for a,b,c,d,e,expect in [(200,400,True,False,True,'accepted'),(201,200,True,False,True,'expired'),
            (201,500,False,False,False,'uncertain'),(5,10,False,False,True,'low'),
            (5,10,True,True,True,'missing'),(np.nan,10,True,False,True,'missing')]:
        self.assertEqual(reason(a,b,c,d,e),expect)
        self.assertEqual(bool(accept(a,b,c and e,d)),expect=='accepted')
 def test_negative_control(self):
    m,x=generate('pilot')
    y=trucks(m)
    base=resolve(m,y,False)
    for i,a in enumerate('ABCDEF'):
        disabled=accept(3*i,m.cutoff,True,False,False)
        other=resolve(m,y,disabled)
        for key in base:np.testing.assert_array_equal(other[key],base[key])
    self.assertTrue(np.all(m.cutoff.to_numpy()==np.maximum(-50,np.floor(m.budget_ms/50)*50)))
 def test_geometric_label(self):
    m,x=generate('pilot')
    y=trucks(m)
    self.assertTrue(np.all(labels(m,y)[m.traffic=='empty']==0))
    self.assertTrue(np.all(labels(m,y)[m.traffic=='turn']==0))
 def test_gradient(self):
    rng=np.random.default_rng(21)
    z=rng.normal(size=(11,8,8))
    y=np.arange(11)%2
    w=[np.array(a) for a in fit(z,y,11,epochs=0)['params']]
    s,state=fwd(z,w)
    g=grad(y,s,w,state)
    def loss():
        a,_=fwd(z,w)
        return (np.logaddexp(0,a)-a*y).mean()
    for param,der in zip(w,g):
        param.flat[0]+=1e-6
        high=loss()
        param.flat[0]-=2e-6
        low=loss()
        param.flat[0]+=1e-6
        self.assertAlmostEqual(der.flat[0],(high-low)/2e-6,places=6)
if __name__=='__main__':unittest.main()
