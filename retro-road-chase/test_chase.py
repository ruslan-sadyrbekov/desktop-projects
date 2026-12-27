import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import unittest
import pygame
from run import Game, EnemyCar, Missile, Obstacle, PowerUp, STAGE_DISTANCE, START_TIME


class ChaseChecks(unittest.TestCase):
    def setUp(self):
        self.game = Game()
        self.addCleanup(pygame.quit)

    def test_update_and_render(self):
        g = self.game
        for _ in range(120):
            g.update(1 / 60)
        g.draw()
        self.assertAlmostEqual(g.player.distance, 510, places=4)
        self.assertAlmostEqual(g.stage_time, START_TIME - 2, places=4)
        self.assertTrue(g.enemies)
        self.assertEqual(g.player.lives, 3)

    def test_missile_collision_and_cooldown(self):
        g = self.game
        self.assertEqual(len(g.player.shoot()), 1)
        self.assertEqual(g.player.shoot(), [])
        g.enemies = [EnemyCar(200, 200, 120, 1)]
        g.missiles = [Missile(200, 200, -690)]
        g.handle_collisions()
        self.assertEqual(g.player.score, 150)
        self.assertEqual(g.enemies, [])
        self.assertEqual(g.missiles, [])

    def test_jump_crash_and_game_over(self):
        g = self.game
        g.player.invincible = 0
        g.player.jump()
        g.obstacles = [Obstacle(g.player.x, g.player.y, 48, 22)]
        g.handle_collisions()
        self.assertEqual(g.player.lives, 3)
        g.player.jump_timer = 0
        g.handle_collisions()
        self.assertEqual(g.player.lives, 2)
        g.player.invincible = 0
        g.player.lives = 1
        g.handle_collisions()
        self.assertTrue(g.game_over)
        self.assertEqual(g.player.lives, 0)

    def test_checkpoint_and_timeout(self):
        g = self.game
        g.player.distance = STAGE_DISTANCE
        g.missiles = [Missile(200, 200, -690)]
        g.update(1 / 60)
        self.assertEqual(g.stage, 2)
        self.assertEqual(g.player.distance, 0)
        self.assertGreater(g.player.score, 0)
        self.assertEqual(g.missiles, [])
        g.stage_time = 0.01
        g.update(1 / 60)
        self.assertTrue(g.game_over)

    def test_powerup_and_event_restart_exit(self):
        g = self.game
        g.powerups = [PowerUp(g.player.x, g.player.y, "M")]
        g.handle_collisions()
        self.assertEqual(g.player.missile_level, 2)
        self.assertEqual(len(g.player.shoot()), 3)
        g.end_game()
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertTrue(g.handle_events())
        self.assertFalse(g.game_over)
        self.assertEqual(g.player.missile_level, 1)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertFalse(g.handle_events())


if __name__ == "__main__":
    unittest.main()
