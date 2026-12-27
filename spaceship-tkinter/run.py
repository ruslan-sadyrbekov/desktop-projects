import argparse
import json
import tkinter as tk
from abc import ABC, abstractmethod
from pathlib import Path


class Spaceship(ABC):
    def __init__(self, canvas, x, y, width, height, color, speed=20, health=1):
        self.canvas = canvas
        self.width = width
        self.height = height
        self.speed = speed
        self.health = health
        self.id = canvas.create_rectangle(
            x, y, x + width, y + height, fill=color, outline="black"
        )
        self.bullets = []

    def move_left(self):
        x1 = self.canvas.coords(self.id)[0]
        self.canvas.move(self.id, -min(self.speed, x1), 0)

    def move_right(self):
        x2 = self.canvas.coords(self.id)[2]
        width = int(self.canvas.cget("width"))
        self.canvas.move(self.id, min(self.speed, width - x2), 0)

    @abstractmethod
    def shoot(self):
        pass

    def update_bullets(self):
        for bullet in self.bullets:
            bullet.move()
        self.bullets = [bullet for bullet in self.bullets if bullet.active]


class Bullet(ABC):
    def __init__(self, canvas, x, y, width, height, color, speed, damage):
        self.canvas = canvas
        self.speed = speed
        self.damage = damage
        self.active = True
        self.id = canvas.create_rectangle(
            x, y, x + width, y + height, fill=color, outline="black"
        )

    def remove(self):
        self.active = False
        self.canvas.delete(self.id)

    @abstractmethod
    def move(self):
        pass


class BasicBullet(Bullet):
    def move(self):
        if self.active:
            self.canvas.move(self.id, 0, -self.speed)
            if self.canvas.coords(self.id)[3] < 0:
                self.remove()


class Defender(Spaceship):
    def __init__(self, canvas):
        width = int(canvas.cget("width"))
        height = int(canvas.cget("height"))
        super().__init__(canvas, (width - 95) / 2, height - 100, 95, 50,
                         color="purple", speed=20, health=3)

    def shoot(self):
        x1, y1, x2, _ = self.canvas.coords(self.id)
        self.bullets.append(BasicBullet(
            self.canvas, (x1 + x2) / 2 - 6, y1 - 10,
            12, 10, "yellow", 20, 1
        ))


class InvaderLevel1(Spaceship):
    def __init__(self, canvas, x, y):
        super().__init__(canvas, x, y, 40, 30, color="red", speed=5)

    def shoot(self):
        pass


class GameApp:
    def __init__(self, root, width=800, height=600, bg="black", auto_start=True):
        self.root = root
        self.width = width
        self.height = height
        self.auto_start = auto_start
        self.after_id = None
        root.title("Spaceship - OOP Exercise")
        root.resizable(False, False)
        self.canvas = tk.Canvas(root, width=width, height=height,
                                bg=bg, highlightthickness=0)
        self.canvas.pack()
        root.bind("<Right>", self.on_right)
        root.bind("<Left>", self.on_left)
        root.bind("<space>", self.on_shoot)
        root.bind("<r>", self.restart)
        root.bind("<Escape>", self.close)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.restart()

    def cancel_update(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def restart(self, event=None):
        self.cancel_update()
        self.canvas.delete("all")
        self.defender = Defender(self.canvas)
        self.invaders = []
        self.enemy_direction = 1
        self.enemy_speed = 10
        self.enemy_drop = 20
        self.score = 0
        self.game_over = False
        self.win = False
        self.score_text = self.canvas.create_text(
            10, 10, anchor="nw", fill="white", text="Score: 0"
        )
        self.canvas.create_text(
            self.width - 10, 10, anchor="ne", fill="white",
            text="Left/Right: move   Space: shoot   R: restart"
        )
        self.status_text = self.canvas.create_text(
            self.width // 2, self.height // 2, fill="yellow",
            font=("Arial", 20), text=""
        )
        self.spawn_pyramid_enemies()
        if self.auto_start:
            self.after_id = self.root.after(50, self.game_update)

    def spawn_pyramid_enemies(self, rows=4):
        for row in range(rows):
            count = row + 1
            start_x = self.width / 2 - (count - 1) * 60 / 2 - 20
            for col in range(count):
                self.invaders.append(InvaderLevel1(
                    self.canvas, start_x + col * 60, 50 + row * 50
                ))

    def on_left(self, event=None):
        if not self.game_over and not self.win:
            self.defender.move_left()

    def on_right(self, event=None):
        if not self.game_over and not self.win:
            self.defender.move_right()

    def on_shoot(self, event=None):
        if not self.game_over and not self.win:
            self.defender.shoot()

    def move_enemies_group(self):
        if not self.invaders:
            return
        coords = [self.canvas.coords(enemy.id) for enemy in self.invaders]
        left = min(rect[0] for rect in coords)
        right = max(rect[2] for rect in coords)
        dx = self.enemy_direction * self.enemy_speed
        if left + dx < 0 or right + dx > self.width:
            dx = -left if dx < 0 else self.width - right
            self.enemy_direction *= -1
            for enemy in self.invaders:
                self.canvas.move(enemy.id, dx, self.enemy_drop)
        else:
            for enemy in self.invaders:
                self.canvas.move(enemy.id, dx, 0)

    def check_collisions(self):
        for bullet in self.defender.bullets:
            if not bullet.active:
                continue
            bx1, by1, bx2, by2 = self.canvas.coords(bullet.id)
            for enemy in self.invaders[:]:
                ex1, ey1, ex2, ey2 = self.canvas.coords(enemy.id)
                if bx1 < ex2 and bx2 > ex1 and by1 < ey2 and by2 > ey1:
                    bullet.remove()
                    enemy.health -= bullet.damage
                    if enemy.health <= 0:
                        self.canvas.delete(enemy.id)
                        self.invaders.remove(enemy)
                        self.score += 10
                        self.canvas.itemconfigure(self.score_text, text=f"Score: {self.score}")
                        if self.score % 50 == 0:
                            self.enemy_speed += 15
                    break
        self.defender.bullets = [bullet for bullet in self.defender.bullets if bullet.active]

    def check_win_lose(self):
        if not self.invaders:
            self.win = True
            self.canvas.itemconfigure(self.status_text, text="YOU WIN!  Press R")
            return
        defender_y = self.canvas.coords(self.defender.id)[1]
        for enemy in self.invaders:
            if self.canvas.coords(enemy.id)[3] >= defender_y:
                self.game_over = True
                self.canvas.itemconfigure(self.status_text, text="GAME OVER  Press R")
                return

    def step(self):
        if self.game_over or self.win:
            return
        self.defender.update_bullets()
        self.move_enemies_group()
        self.check_collisions()
        self.check_win_lose()

    def game_update(self):
        self.after_id = None
        self.step()
        if not self.game_over and not self.win:
            self.after_id = self.root.after(50, self.game_update)

    def close(self, event=None):
        self.cancel_update()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def run_check():
    root = tk.Tk()
    game = GameApp(root)
    result = {}
    initial_x = game.canvas.coords(game.defender.id)[0]
    initial_enemy_x = game.canvas.coords(game.invaders[0].id)[0]

    def play():
        game.on_left()
        game.on_shoot()

    def finish():
        result.update(
            ship_moved=game.canvas.coords(game.defender.id)[0] < initial_x,
            formation_moved=game.canvas.coords(game.invaders[0].id)[0] != initial_enemy_x,
            bullet_count=len(game.defender.bullets),
            initial_enemies=len(game.invaders),
        )
        game.close()

    root.after(10, play)
    root.after(250, finish)
    game.run()
    if not (result["ship_moved"] and result["formation_moved"]
            and result["bullet_count"] == 1 and result["initial_enemies"] == 10):
        raise RuntimeError(f"Game check failed: {result}")
    out = Path(__file__).parent / "outputs"
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        run_check()
    else:
        GameApp(tk.Tk()).run()
