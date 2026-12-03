import random
from dataclasses import dataclass
from core import Metrics

@dataclass
class Result:
    route: list
    metrics: Metrics
    history: list
    mean_history: list


def solve(problem, iterations=100, population=40, mutation=0.25, crossover=0.9, seed=42):
    if iterations<1 or population<2 or not 0<=mutation<=1 or not 0<=crossover<=1:
        raise ValueError('Некорректные параметры ГА')
    rng=random.Random(seed); ids=problem.ids; n=len(ids)
    pop=[rng.sample(ids,n) for _ in range(population)]
    best=Result([],Metrics(),[],[])
    def cross(a,b):
        if n<2 or rng.random()>crossover:return a[:]
        i,j=sorted(rng.sample(range(n+1),2));segment=a[i:j];rest=[x for x in b if x not in segment]
        return rest[:i]+segment+rest[i:]
    for _ in range(iterations):
        ranked=sorted([(problem.decode(x),x) for x in pop],key=lambda item:item[0][1].score,reverse=True)
        (route,m),_=ranked[0]
        if m.score>best.metrics.score:best.route,best.metrics=route,m
        best.history.append(best.metrics.score)
        best.mean_history.append(sum(r[0][1].score for r in ranked)/population)
        def parent():return min(rng.sample(range(population),min(3,population)))
        new=[ranked[0][1][:]]
        while len(new)<population:
            child=cross(ranked[parent()][1],ranked[parent()][1])
            if n>1 and rng.random()<mutation:
                i,j=rng.sample(range(n),2);child[i],child[j]=child[j],child[i]
            new.append(child)
        pop=new
    return best
