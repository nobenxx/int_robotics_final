import curses, random, math, time, sys
import final_screen_manager
import final_microgames

class GameEngine:

    def __init__(self, stdscr):
        self.timer = 0
        curses.cbreak
        stdscr.nodelay(True)
        stdscr.clear()
        self.screen = final_screen_manager.ScreenManager(stdscr)
        self.duration_multiplier = 2

        self.microgame = final_microgames.Simon(duration_multiplier=1)
        self.microgame.screen = self.screen
        self.microgame.start()

    def update(self, dt: float):
        self.screen.update(dt)
        self.microgame.update(dt)

def main(stdscr: curses.window):
    engine = GameEngine(stdscr)

    engine.screen.open_pad(0.5)

    fps = 60

    while(True):
        time.sleep(1/fps)
        engine.update(1/fps)


if __name__ == '__main__':
    if len(sys.argv) < 0:
        print("Usage: python3 qnode.py robot_name target_visits discount reward punishment")
    else:
        curses.wrapper(main)