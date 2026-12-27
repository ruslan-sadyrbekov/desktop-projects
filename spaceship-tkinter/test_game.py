import tkinter as tk
import unittest

from run import GameApp


class GameChecks(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.game = GameApp(self.root, auto_start=False)
        self.addCleanup(self.game.close)

    def test_move_limits(self):
        for _ in range(50):
            self.game.on_left()
        self.assertEqual(self.game.canvas.coords(self.game.defender.id)[0], 0)
        for _ in range(60):
            self.game.on_right()
        self.assertEqual(self.game.canvas.coords(self.game.defender.id)[2], 800)

    def test_formation_and_border(self):
        g = self.game
        self.assertEqual(len(g.invaders), 10)
        right = max(g.canvas.coords(e.id)[2] for e in g.invaders)
        for e in g.invaders:
            g.canvas.move(e.id, g.width - right - 3, 0)
        y = g.canvas.coords(g.invaders[0].id)[1]
        g.move_enemies_group()
        self.assertEqual(g.enemy_direction, -1)
        self.assertEqual(max(g.canvas.coords(e.id)[2] for e in g.invaders), 800)
        self.assertEqual(g.canvas.coords(g.invaders[0].id)[1], y + 20)
        g.move_enemies_group()
        self.assertEqual(max(g.canvas.coords(e.id)[2] for e in g.invaders), 790)

    def test_bullet_motion_and_cleanup(self):
        g = self.game
        g.on_shoot()
        b = g.defender.bullets[0]
        y = g.canvas.coords(b.id)[1]
        g.defender.update_bullets()
        self.assertEqual(g.canvas.coords(b.id)[1], y - 20)
        for _ in range(30):
            g.defender.update_bullets()
        self.assertFalse(b.active)
        self.assertEqual(g.defender.bullets, [])
        self.assertEqual(g.canvas.coords(b.id), [])

    def hit_enemy(self):
        g = self.game
        g.on_shoot()
        b = g.defender.bullets[-1]
        e = g.invaders[0]
        x, y, _, _ = g.canvas.coords(e.id)
        g.canvas.coords(b.id, x + 5, y + 5, x + 17, y + 15)
        g.check_collisions()
        self.assertFalse(b.active)

    def test_collision_score_speed_and_win(self):
        g = self.game
        for _ in range(5):
            self.hit_enemy()
        self.assertEqual(g.score, 50)
        self.assertEqual(g.enemy_speed, 25)
        for _ in range(5):
            self.hit_enemy()
        g.check_win_lose()
        self.assertTrue(g.win)
        self.assertEqual(g.score, 100)
        g.on_shoot()
        self.assertFalse(g.defender.bullets)
        g.restart()
        self.assertEqual(len(g.invaders), 10)
        self.assertEqual(g.score, 0)
        self.assertFalse(g.win)

    def test_game_over_and_restart(self):
        g = self.game
        g.canvas.coords(g.invaders[0].id, 10, 480, 50, 510)
        g.check_win_lose()
        self.assertTrue(g.game_over)
        x = g.canvas.coords(g.defender.id)[0]
        g.on_right()
        self.assertEqual(g.canvas.coords(g.defender.id)[0], x)
        g.restart()
        self.assertFalse(g.game_over)
        self.assertEqual(len(g.invaders), 10)


if __name__ == "__main__":
    unittest.main()
