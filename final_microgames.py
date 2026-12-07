#curses will be handled entirely within the screen manager
import time, math, random
from typing import TYPE_CHECKING
import final_screen_manager

if TYPE_CHECKING:
    from final_game_engine import GameEngine

class Microgame():
    def __init__(self):
        self.won = False # some games will start as won and are lost by some condition; include this in init
        self.difficulty = 1 # 1-3
        self.duration = 5
        self.screen: final_screen_manager.ScreenManager
        self.elapsed = 0
        self.finished = False
        self.name = "MICROGAME"
        self.engine: "GameEngine"

    def start(self):
        self.duration_multiplier = self.engine.duration_multiplier
        self.screen.game_header = self.name
        pass

    def update(self, dt: float): # dt is the time since last frame update
        self.elapsed += dt
        if(self.elapsed > self.duration * self.duration_multiplier):
            self.finished = True
        pass

    def multiply_duration(self):
        self.duration = self.duration * self.duration_multiplier

class Simon(Microgame):
    def __init__(self):
        super().__init__()
        self.duration = 1
        self.name = "Simon"

    def start(self):
        super().start()
        self.screen.fill_game(".")
        pass

    def update(self, dt:float):
        super().update(dt)
        self.screen.write_center(str(self.elapsed))
        pass
