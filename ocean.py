"""Deterministic neuroevolution model, independent of the display."""
from dataclasses import dataclass
from math import sin, cos, tanh, hypot, tau
from random import Random
from statistics import mean

WIDTH, HEIGHT = 830, 530
SIZE, DURATION = 40, 450
HIDDEN = 5
WEIGHTS = 7 * HIDDEN + HIDDEN + 1


def steer(weights, inputs):
    """Six sensory inputs, five tanh neurons and one signed turn output."""
    total = weights[-1]
    for i in range(HIDDEN):
        start = i * 7
        value = weights[start + 6]
        for j, signal in enumerate(inputs):
            value += weights[start + j] * signal
        total += weights[35 + i] * tanh(value)
    return tanh(total)


@dataclass
class Fish:
    x: float
    y: float
    angle: float
    genes: tuple
    meals: int = 0
    age: int = 0
    alive: bool = True

    @property
    def score(self):
        return self.meals + 3 * self.age / DURATION


def sense(x, y, c, s, point):
    dx, dy = point[0] - x, point[1] - y
    d = max(1, hypot(dx, dy))
    return (dx*c + dy*s)/d, (dy*c - dx*s)/d, max(0, 1-d/180)


class Ocean:
    def __init__(self, seed=42, predators=2):
        self.seed = seed
        self.rng = Random(seed)
        self.history = []
        self.predators = predators
        self.start([tuple(self.rng.gauss(0, 0.8) for _ in range(WEIGHTS))
                    for _ in range(SIZE)])

    def point(self):
        return self.rng.randrange(16, WIDTH-16), self.rng.randrange(16, HEIGHT-16)

    def start(self, genomes):
        self.tick = 0
        self.school = [Fish(*self.point(), self.rng.random()*tau, g) for g in genomes]
        self.food = [self.point() for _ in range(55)]
        self.sharks = [[*self.point(), 0] for _ in range(self.predators)]
        self.initial_predators = self.predators

    def adjust(self, delta):
        count = max(0, min(6, self.predators + delta))
        while len(self.sharks) < count:
            self.sharks.append([*self.point(), 0])
        del self.sharks[count:]
        self.predators = count

    def move(self, fish):
        x, y = fish.x, fish.y
        c, s = cos(fish.angle), sin(fish.angle)

        def distance(p):
            return (p[0]-x)**2 + (p[1]-y)**2

        food = min(self.food, key=distance)
        danger = (sense(x,y,c,s,min(self.sharks, key=distance))
                  if self.sharks else (0,0,0))
        fish.angle += 0.32 * steer(fish.genes, sense(x,y,c,s,food) + danger)
        fish.x = (x + 3*cos(fish.angle)) % WIDTH
        fish.y = (y + 3*sin(fish.angle)) % HEIGHT
        fish.age += 1
        if distance(food) < 100:
            self.food[self.food.index(food)] = self.point()
            fish.meals += 1

    def step(self):
        from math import atan2
        self.tick += 1
        for f in self.school:
            if f.alive:
                self.move(f)
        for shark in self.sharks:
            x, y, _ = shark
            prey = min((f for f in self.school if f.alive),
                       key=lambda f: (f.x-x)**2 + (f.y-y)**2, default=None)
            if prey is None:
                break
            angle = atan2(prey.y-y, prey.x-x)
            shark[:] = [x+2.3*cos(angle), y+2.3*sin(angle), angle]
            if hypot(prey.x-shark[0], prey.y-shark[1]) < 14:
                prey.alive = False
        if self.tick >= DURATION or not any(f.alive for f in self.school):
            self.evolve()

    def evolve(self):
        ranked = sorted(self.school, key=lambda f: f.score, reverse=True)
        self.history.append((len(self.history)+1, mean(f.score for f in ranked),
                             ranked[0].score, sum(f.alive for f in ranked),
                             self.initial_predators, self.predators))
        children = [f.genes for f in ranked[:2]]
        while len(children) < SIZE:
            a, b = self.rng.sample(ranked[:10], 2)
            genes = []
            for pair in zip(a.genes, b.genes):
                w = self.rng.choice(pair)
                if self.rng.random() < 0.12:
                    w += self.rng.gauss(0, 0.28)
                genes.append(w)
            children.append(tuple(genes))
        self.rng.shuffle(children)
        self.start(children)
