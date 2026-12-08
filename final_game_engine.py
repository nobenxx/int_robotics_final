import curses, random, math, time, sys
import final_screen_manager
from final_screen_manager import ScreenAction
import final_microgames as games
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import final_project_interface as interface

game_list = [games.Clear, games.Turn, games.Simon, games.Cover] #no parantheses because they are instantiated at runtime
#master list: [games.Clear, games.Turn, games.Simon, games.Cover]

class EngineAction(Enum): #Basically works as engine flags for defining when actions happen
    NONE = 0
    BEGIN = 1 #1F flag
    END = 2 #1F flag
    GAMING = 3

def rotate_string(s, n):
    n = n % len(s)
    return s[n:] + s[:n]

class GameEngine:

    def __init__(self, stdscr, interface: "interface.RobotInterface"):
        self.action = EngineAction.NONE
        self.timer = 0
        curses.cbreak()
        stdscr.nodelay(True)
        stdscr.clear()
        self.screen = final_screen_manager.ScreenManager(stdscr)
        self.duration_multiplier = 1
        self.difficulty = 1
        self.lives = 3
        self.screen.lives = self.lives
        self.streak = 0
        self.interface = interface
        self.menu = True
        self.total_elapsed = 0
        self.microgame: games.Microgame
        self.microgame = None

    def begin(self):
         self.action = EngineAction.BEGIN

    def update(self, dt: float):
        self.total_elapsed += dt
        if(self.menu):
            pass
            self.screen.set_background(rotate_string("+     ", int(self.total_elapsed * 10)))
            self.screen.update(dt)
            self.screen.write_to_screen()
        else:
            if(self.action == EngineAction.BEGIN):
                        self.begin_random_game()
                        self.action = EngineAction.GAMING

            #update screen game info
            self.screen.game_progress = self.microgame.progress()
            self.screen.lives = self.lives

            self.screen.update(dt)
            self.microgame.update(dt)
            self.screen.write_to_screen()

            if(self.microgame.finished and self.running):
                self.close_game()
                if(self.microgame.won):
                    self.screen.set_background("YOU WON ")
                    self.win_jingle()
                    self.streak += 1
                else:
                    self.screen.set_background("YOU LOST ")
                    self.lose_jingle()
                    self.lives -= 1
                    self.streak = 0
                    self.difficulty = 1
                    self.duration_multiplier = 1

    def process_keystroke(self, k: str):
        if self.microgame is not None:
            self.microgame.process_keystroke(k)
        if(self.menu):
            if(k == "1"):
                self.menu = False
                self.screen.menu = False
                self.begin()


    def start_next(self):
        if(self.streak % 5 == 2):
            self.screen.set_background("SPEED UP! ")
            self.duration_multiplier *= 0.9
            self.speed_up_jingle()
        elif(self.streak % 5 == 4 and self.difficulty < 3):
            self.screen.set_background("DIFFICULTY UP! ")
            self.difficulty = min(3, self.difficulty + 1)
            self.difficulty_jingle()
        else:
            pass
        self.begin_random_game()
        pass

    def begin_random_game(self):
        self.open_game(game_list[random.randint(0, len(game_list)-1)]())

    def open_game(self, game: games.Microgame):
        self.interface.mark()
        self.microgame = game
        self.microgame.screen = self.screen
        self.microgame.engine = self
        self.microgame.interface = self.interface
        self.microgame.difficulty = self.difficulty
        self.screen.begin_sequence([ScreenAction.BRING, ScreenAction.OPEN], 0.5)
        self.running = True


        self.microgame.start()

    def close_game(self):
        self.running = False
        self.screen.begin_sequence([ScreenAction.CLOSE, ScreenAction.SWIPE], 0.5, callback = self.start_next)

    def difficulty_jingle(self):
        self.interface.play_notes([(196, 0.15), (196, 0.15), (196, 0.15), (156, 1)])

    def speed_up_jingle(self):
        self.interface.play_notes([(261, 0.15), (294, 0.15), (329, 0.15), (261, 0.1), (294, 0.1), (329, 0.1), (261, 0.05), (294, 0.05), (329, 0.05)])

    def win_jingle(self):
        self.interface.play_notes([(440, 0.1), (523, 0.1)])

    def lose_jingle(self):
        self.interface.play_notes([(220, 0.3), (165, 0.5)])
        
    

def main(stdscr: curses.window):
    engine = GameEngine(stdscr)
    engine.action = EngineAction.BEGIN

    fps = 60

    while(True):
        time.sleep(1/fps)
        engine.update(1/fps)


if __name__ == '__main__':
    if len(sys.argv) < 0:
        print("Usage: python3 qnode.py robot_name target_visits discount reward punishment")
    else:
        curses.wrapper(main)