"""Parameter sweep for the standard coursework scenario."""
from pathlib import Path
import sys
import csv
from time import perf_counter
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import Problem, Limits, load_places
from algorithms import genetic, ant_colony


def main():
    places = [p for p in load_places() if p.category != 'Религиозные объекты']
    problem = Problem(places, Limits(3000, 480, 10, 4.5))
    configs = [
        ('GA', 'mutation', [0, 0.1, 0.25, 0.5, 0.9], genetic.solve,
         {'population': 30, 'crossover': 0.9}),
        ('ACO', 'evaporation', [0.05, 0.15, 0.3, 0.5, 0.8], ant_colony.solve,
         {'ants': 30, 'alpha': 1.0, 'beta': 2.0}),
    ]
    path = Path(__file__).with_name('sweep.csv')
    rows = []
    for algorithm, parameter, values, solver, fixed in configs:
        for value in values:
            group = []
            for seed in range(5):
                kwargs = dict(fixed, **{parameter: value})
                start = perf_counter()
                result = solver(problem, iterations=40, seed=seed, **kwargs)
                elapsed = perf_counter() - start
                m = result.metrics
                assert problem.feasible(m)
                assert len(result.route) == len(set(result.route))
                assert len(result.history) == 40
                first = result.history.index(result.history[-1]) + 1
                row = [algorithm, parameter, value, seed, m.score,
                       len(result.route), elapsed, first]
                rows.append(row)
                group.append(row)
            print(f'{algorithm} {parameter}={value:g}: '
                  f'score={mean(r[4] for r in group):.2f}; '
                  f'sd={stdev(r[4] for r in group):.2f}; '
                  f'iteration={mean(r[7] for r in group):.1f}; '
                  f'seconds={mean(r[6] for r in group):.3f}')
    assert len(rows) == 50
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['algorithm', 'parameter', 'value', 'seed', 'score',
                         'count', 'runtime_seconds', 'first_best_iteration'])
        writer.writerows(rows)
    print(f'Saved {len(rows)} runs: {path}')


if __name__ == '__main__':
    main()
