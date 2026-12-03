from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import csv
from time import perf_counter
from core import Problem, Limits, load_places
from algorithms import genetic, ant_colony


def main():
    path=Path(__file__).with_name('results.csv');history_path=path.with_name('history.csv')
    with path.open('w',encoding='utf-8-sig',newline='') as f, history_path.open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.writer(f);hw=csv.writer(h)
        w.writerow(['scenario','algorithm','seed','score','reward','count','cost','km','minutes','runtime_seconds','first_best_iteration']);hw.writerow(['scenario','algorithm','seed','iteration','best','mean'])
        for label,limits in [('short',Limits(1000,180,4)),('standard',Limits()),('extended',Limits(5000,600,15))]:
            p=Problem([x for x in load_places() if x.category!='Религиозные объекты'],limits)
            for name,solver,kw in [('GA',genetic.solve,{'population':30}),('ACO',ant_colony.solve,{'ants':30})]:
                for seed in range(5):
                    t=perf_counter();r=solver(p,iterations=40,seed=seed,**kw);elapsed=perf_counter()-t;m=r.metrics
                    assert p.feasible(m)
                    w.writerow([label,name,seed,m.score,m.reward,len(r.route),m.cost,m.km,m.minutes,elapsed,r.history.index(r.history[-1])+1])
                    hw.writerows((label,name,seed,i,b,a) for i,(b,a) in enumerate(zip(r.history,r.mean_history),1))
    print(path)
if __name__=='__main__':main()
