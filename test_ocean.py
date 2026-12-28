import os
import tempfile
import unittest
from pathlib import Path

from ocean import DURATION, Ocean, SIZE, WEIGHTS, steer


class ModelTests(unittest.TestCase):
    def test_repeatability(self):
        a, b = Ocean(10), Ocean(10)
        for _ in range(30):
            a.step()
            b.step()
        self.assertEqual(a.school, b.school)
        self.assertEqual(a.food, b.food)

    def test_selection(self):
        m = Ocean()
        m.school[4].meals = 10
        m.school[6].meals = 9
        elites = [m.school[i].genes for i in (4, 6)]
        m.evolve()
        self.assertEqual(len(m.school), SIZE)
        for g in elites:
            self.assertIn(g, [f.genes for f in m.school])
        self.assertTrue(all(len(f.genes) == WEIGHTS for f in m.school))

    def test_no_predators(self):
        m = Ocean(predators=0)
        for _ in range(DURATION):
            m.step()
        self.assertEqual(m.history[0][3], SIZE)
        self.assertEqual(m.tick, 0)

    def test_extinction(self):
        m = Ocean()
        for fish in m.school:
            fish.alive = False
        m.step()
        self.assertEqual(m.history[0][3], 0)
        self.assertTrue(all(f.alive for f in m.school))

    def test_neutral_network(self):
        self.assertEqual(steer([0]*WEIGHTS, [1]*6), 0)


class InterfaceTests(unittest.TestCase):
    def test_controls(self):
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        import pygame as pg
        from main import Lab
        pg.display.init()
        pg.font.init()
        self.addCleanup(pg.quit)
        lab = Lab(42)
        lab.action("pause")
        self.assertTrue(lab.paused)
        lab.action("speed")
        self.assertEqual(lab.speed, 1)
        for _ in range(10):
            lab.action("plus")
        self.assertEqual(len(lab.model.sharks), 6)
        lab.action("minus")
        self.assertEqual(len(lab.model.sharks), 5)
        lab.render(pg.display.set_mode((1200,740)))
        lab.model.evolve()
        with tempfile.TemporaryDirectory() as tmp:
            from contextlib import chdir
            with chdir(tmp):
                lab.action("save")
                self.assertEqual(len(Path("historico.csv").read_text().splitlines()), 2)
        lab.action("reset")
        self.assertFalse(lab.model.history)


if __name__ == "__main__":
    unittest.main()

