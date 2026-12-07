import curses, random, math, time, sys
import final_screen_manager
from final_screen_manager import ScreenAction
import final_microgames as games
from enum import Enum

game_list = [games.Simon] #no parantheses because they are instantiated at runtime

class EngineAction(Enum): #Basically works as engine flags for defining when actions happen
    NONE = 0
    BEGIN = 1 #1F flag
    END = 2 #1F flag
    GAMING = 3

class GameEngine:

    def __init__(self, stdscr):
        self.action = EngineAction.NONE
        self.timer = 0
        curses.cbreak
        stdscr.nodelay(True)
        stdscr.clear()
        self.screen = final_screen_manager.ScreenManager(stdscr)
        self.duration_multiplier = 2

    def update(self, dt: float):

        if(self.action == EngineAction.BEGIN):
                    self.begin_random_game()
                    self.action = EngineAction.GAMING

        self.screen.update(dt)
        self.microgame.update(dt)

        if(self.microgame.finished and self.running):
            self.close_game()

        

    def begin_random_game(self):
        self.open_game(game_list[random.randint(0, len(game_list)-1)]())

    def open_game(self, game: games.Microgame):
        self.microgame = game
        self.microgame.screen = self.screen
        self.microgame.engine = self
        self.screen.begin_sequence([ScreenAction.BRING, ScreenAction.OPEN], 0.5)
        self.running = True

        self.microgame.start()

    def close_game(self):
        self.running = False
        self.screen.begin_sequence([ScreenAction.CLOSE, ScreenAction.SWIPE], 0.5, callback = self.begin_random_game)

def main(stdscr: curses.window):
    engine = GameEngine(stdscr)
    engine.action = EngineAction.BEGIN

    fps = 20

    while(True):
        time.sleep(1/fps)
        engine.update(1/fps)


if __name__ == '__main__':
    if len(sys.argv) < 0:
        print("Usage: python3 qnode.py robot_name target_visits discount reward punishment")
    else:
        curses.wrapper(main)