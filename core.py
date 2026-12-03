from dataclasses import dataclass
from pathlib import Path
from math import radians, sin, cos, asin, sqrt
import csv

@dataclass(frozen=True)
class Place:
    id: int
    name: str
    category: str
    lat: float
    lon: float
    cost: int
    minutes: int
    reward: int

@dataclass(frozen=True)
class Limits:
    budget: float = 3000
    minutes: float = 480
    km: float = 10
    speed: float = 4.5

@dataclass(frozen=True)
class Metrics:
    cost: float = 0
    minutes: float = 0
    km: float = 0
    reward: float = 0

    @property
    def score(self):
        return self.reward - 0.1 * self.km


def load_places(path=None):
    path = path or Path(__file__).parent / 'data/attractions.csv'
    with open(path, encoding='utf-8-sig', newline='') as f:
        return [Place(int(r['id']), r['name'], r['category'], float(r['lat']), float(r['lon']), int(r['cost']), int(r['minutes']), int(r['reward'])) for r in csv.DictReader(f)]


def haversine(a,b):
    lat1,lon1,lat2,lon2=map(radians,(*a,*b))
    h=sin((lat2-lat1)/2)**2+cos(lat1)*cos(lat2)*sin((lon2-lon1)/2)**2
    return 6371*2*asin(sqrt(min(1,h)))

class Problem:
    def __init__(self, places, limits=Limits(), start=(52.287263,104.281245), factor=1.25):
        if limits.speed<=0 or min(limits.budget,limits.minutes,limits.km)<0 or factor<1:
            raise ValueError('Некорректные ограничения')
        self.places={p.id:p for p in places}; self.ids=list(self.places);self.limits=limits;self.start=start
        coords={0:start,**{p.id:(p.lat,p.lon) for p in places}}
        self.dist={(i,j):haversine(a,b)*factor for i,a in coords.items() for j,b in coords.items()}

    def extend(self, last, m, node):
        p=self.places[node]
        # Metrics include return to depot; replace the old return leg.
        delta=self.dist[last,node]+self.dist[node,0]-self.dist[last,0]
        return Metrics(m.cost+p.cost,m.minutes+p.minutes+60*delta/self.limits.speed,m.km+delta,m.reward+p.reward)

    def feasible(self,m):
        l=self.limits
        return m.cost<=l.budget and m.minutes<=l.minutes+1e-8 and m.km<=l.km+1e-8

    def evaluate(self,route):
        if len(set(route))!=len(route): raise ValueError('Повтор объекта')
        m=Metrics();last=0
        for node in route:
            m=self.extend(last,m,node);last=node
        return m

    def decode(self,order):
        route=[];m=Metrics();last=0
        for node in order:
            nxt=self.extend(last,m,node)
            if self.feasible(nxt):
                route.append(node);m=nxt;last=node
        return route,m
