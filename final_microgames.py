#curses will be handled entirely within the screen manager
import time, math, random
import final_screen_manager

class Microgame():
    def __init__(self, duration_multiplier:float = 1):
        self.duration_multiplier = duration_multiplier
        self.won = False # some games will start as won and are lost by some condition; include this in init
        self.difficulty = 1 # 1-3
        self.duration = 5
        self.screen: final_screen_manager.ScreenManager
        self.elapsed = 0

    def start(self):
        pass

    def update(self, dt: float): # dt is the time since last frame update
        self.elapsed += dt
        pass

    def multiply_duration(self):
        self.duration = self.duration * self.duration_multiplier

class Simon(Microgame):
    def __init__(self, duration_multiplier:float = 1):
        super().__init__(duration_multiplier = duration_multiplier)
        self.duration = 3

    def start(self):
        self.screen.fill_game('$')
        self.screen.write_center(f"Press the bumpers!\n")
        pass

    def update(self, dt:float):
        super().update(dt)
        self.screen.write_center(str(self.elapsed))
        pass