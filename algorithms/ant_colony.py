import random
from core import Metrics
from algorithms.genetic import Result


def solve(problem,iterations=100,ants=40,evaporation=0.3,alpha=1.,beta=2.,seed=42):
    if iterations<1 or ants<1 or not 0<evaporation<1 or min(alpha,beta)<0:
        raise ValueError('Некорректные параметры ACO')
    rng=random.Random(seed); nodes=[0]+problem.ids
    pher={(i,j):1. for i in nodes for j in nodes if i!=j}
    best=Result([],Metrics(),[],[])
    for _ in range(iterations):
        solutions=[]
        for _ in range(ants):
            route=[];m=Metrics();last=0;remaining=set(problem.ids)
            while remaining:
                candidates=[];weights=[]
                for j in sorted(remaining):
                    nxt=problem.extend(last,m,j)
                    if problem.feasible(nxt):
                        p=problem.places[j]
                        heuristic=p.reward/(1+p.minutes/30+problem.dist[last,j]+p.cost/500)
                        candidates.append((j,nxt));weights.append(pher[last,j]**alpha*heuristic**beta)
                if not candidates:break
                j,m=rng.choices(candidates,weights=weights,k=1)[0];route.append(j);remaining.remove(j);last=j
            solutions.append((route,m))
            if m.score>best.metrics.score:best.route,best.metrics=route,m
        for edge in pher:pher[edge]=max(0.001,pher[edge]*(1-evaporation))
        for route,m in sorted(solutions,key=lambda s:s[1].score,reverse=True)[:max(1,ants//5)]:
            if route:
                for i,j in zip([0]+route,route+[0]):pher[i,j]=min(100,pher[i,j]+max(0,m.score)/100)
        best.history.append(best.metrics.score)
        best.mean_history.append(sum(m.score for _,m in solutions)/ants)
    return best
