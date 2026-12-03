import unittest
from core import Problem, Limits, load_places, Metrics
from algorithms import genetic, ant_colony

class Routes(unittest.TestCase):
    def test_algorithms(self):
        for limits in (Limits(),Limits(0,120,3),Limits(0,0,0)):
            p=Problem(load_places(),limits)
            for solver in (genetic.solve,ant_colony.solve):
                with self.subTest(solver=solver.__module__,limits=limits):
                    r=solver(p,iterations=8,seed=1)
                    self.assertTrue(p.feasible(r.metrics));self.assertEqual(p.evaluate(r.route),r.metrics)
                    self.assertEqual(len(r.route),len(set(r.route)))
                    self.assertEqual(sorted(r.history),r.history)
                    self.assertEqual(r,solver(p,iterations=8,seed=1))
                    if limits.minutes==0:self.assertEqual(r.route,[])
    def test_closed_route(self):
        p=Problem(load_places());n=p.ids[0];m=p.evaluate([n]);self.assertAlmostEqual(m.km,2*p.dist[0,n]);self.assertAlmostEqual(m.minutes,p.places[n].minutes+60*m.km/p.limits.speed)
    def test_empty(self):
        for solver in (genetic.solve,ant_colony.solve):self.assertEqual(solver(Problem([]),iterations=2).metrics,Metrics())
    def test_duplicate(self):
        p=Problem(load_places());self.assertRaises(ValueError,p.evaluate,[1,1])

if __name__=='__main__':unittest.main()
