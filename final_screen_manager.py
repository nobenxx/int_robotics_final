import curses, time, math
from curses.textpad import rectangle
from enum import Enum

class ScreenAction(Enum):
    OPEN = 0
    CLOSE = 1
    SWIPE = 2
    BRING = 3
    NONE = 4


class ScreenManager:

    def __init__(self, stdscr:curses.window):
        self.height, self.width = stdscr.getmaxyx()
        self.stdscr = stdscr
        self.game_pad = curses.newpad(self.height, self.width)
        self.previous_pad = None
        self.pad_top, self.pad_left = 0, 0
        self.game_top, self.game_left = 0, 0
        self.game_height, self.game_width = 0, self.width
        self.game_header = "NAME"

        self.action = ScreenAction.NONE
        self.elapsed = 0 #this starts at 0 when action begins and ends at 1
        self.action_duration = 0
        self.start_spot = 0 #used in different ways for different actions
        self.end_spot = 0
        

    def fill_game(self, character:chr):
        self.game_pad.clear()
        for i in range(self.width * self.height - 1):
            self.game_pad.addch(character)

    def open_pad(self, duration:float):
        self.begin_action(ScreenAction.OPEN, duration)
        
            
    def iterate_open(self):
        self.game_height = int((self.height - 1) * (self.elapsed))
        self.game_top = (self.height // 2) - (self.game_height // 2) - 1

        self.game_width = int((self.width - 1) * (self.elapsed))
        self.game_left = (self.width // 2) - (self.game_width // 2) - 1


    def close_pad(self, duration:float):
        self.begin_action(ScreenAction.CLOSE, duration)
            
    def iterate_close(self):
        self.game_height = int((self.height - 1) * (1 - self.elapsed))
        self.game_top = (self.height // 2) - (self.game_height // 2) - 1

        self.game_width = int((self.width - 1) * (1 - self.elapsed))
        self.game_left = (self.width // 2) - (self.game_width // 2) - 1

    def swipe_pad(self, duration:float):
        self.start_spot = self.game_left
        self.begin_action(ScreenAction.SWIPE, duration)

    def iterate_swipe(self):
        self.game_left = int(lerp(self.marked_spot, -self.game_width, self.elapsed))

    def bring_in_pad(self, duration:float):
        self.end_spot = (self.width // 2) - (self.game_width // 2)
        self.begin_action(ScreenAction.BRING, duration)

    def iterate_bring(self):
        self.game_left = int(lerp(self.width, self.end_spot, self.elapsed))

    def write_center(self, text):
        text = str(text)
        lines = text.split("\n")
        row_offset = -len(lines) // 2
        for line in lines:
            row = max(0, min(self.height // 2 + row_offset, self.height - 2))
            col = max(0, (self.width - len(line)) // 2)
            line = line[:max(0, self.width - 1)]
            if line:
                self.game_pad.addstr(row, col, line)
            row_offset += 1

    def begin_action(self, action: ScreenAction, duration: float):
        self.elapsed = 0
        self.action_duration = duration
        self.action = action
        #match(action):
        #    case(ScreenAction.OPEN):
        #        self.open_pad(duration)
        #    case(ScreenAction.CLOSE):
        #        self.close_pad(duration)
        #    case (ScreenAction.BRING):
        #        self.bring_in_pad(duration)
        #    case (ScreenAction.SWIPE):
        #        self.swipe_pad(duration)

    def update(self, dt: float):
        self.elapsed = min(self.elapsed + (dt / self.action_duration), 1)
        match(self.action):
            case(ScreenAction.OPEN):
                self.iterate_open()
            case(ScreenAction.CLOSE):
                self.iterate_close()
            case(ScreenAction.BRING):
                self.iterate_bring()
            case(ScreenAction.SWIPE):
                self.iterate_swipe()

        self.write_to_screen()

    def write_to_screen(self):
        self.stdscr.clear()
        top = max(0, min(self.game_top, self.height - 1))
        left = max(0, min(self.game_left, self.width - 3))
        bottom = max(top + 2, min(self.game_top + self.game_height, self.height - 2))
        right = max(left + 2, min(self.game_left + self.game_width, self.width - 3))

        rectangle(self.stdscr, top, left, bottom, right)
        self.stdscr.addstr(top, left, self.game_header)
        self.stdscr.noutrefresh()
        self.game_pad.noutrefresh(top, left, 
                                top+1, left+1, 
                                bottom-1, right-1)
        curses.doupdate()


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t




