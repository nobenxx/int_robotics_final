import curses, time, math
from curses.textpad import rectangle
from enum import Enum
from collections.abc import Callable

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
        self.game_top, self.game_left = self.height//2, self.width
        self.game_height, self.game_width = 0, 0
        self.game_header = "NAME"

        self.action = ScreenAction.NONE
        self.elapsed = 0 #this starts at 0 when action begins and ends at 1
        self.action_duration = 1
        self.start_spot = 0 #used in different ways for different actions
        self.end_spot = 0

        self.sequence: list[ScreenAction] = None
        self.sequence_index = 0

        self.background = " "

        self.callback: Callable = None

        self.game_progress = 0.0 #0-1
        self.lives: int
        self.menu = True
    
        

    def fill_game(self, text:str):
        self.game_pad.erase()
        for i in range(self.width * self.height - 1):
            self.game_pad.addch(text[i % len(text)])

    def fill_background(self, text:str):
        self.stdscr.erase()
        for i in range(self.width * self.height - 1):
            self.stdscr.addch(text[i % len(text)])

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
        self.game_left = int(lerp(self.start_spot, -self.game_width, self.elapsed))

    def bring_in_pad(self, duration:float):
        self.end_spot = (self.width // 2) - (self.game_width // 2)
        self.begin_action(ScreenAction.BRING, duration)

    def iterate_bring(self):
        self.game_left = int(lerp(self.width, self.end_spot, self.elapsed))

    def write_center(self, text):
        self.write_at(text, (self.height // 2, self.width // 2))

    def write_at(self, text, pos: tuple[int, int]):
        pos = (int(pos[0]), int(pos[1]))
        text = str(text)
        lines = text.split("\n")
        row_offset = -len(lines) // 2
        for line in lines:
            row = pos[0] + row_offset
            col = pos[1] - len(line) // 2
            if 0 <= row < self.height:
                visible_start = max(0, -col)
                visible_end = min(len(line), self.width - 1 - col)
                visible_line = line[visible_start:visible_end]
                if visible_line:
                    self.game_pad.addstr(row, max(0, col), visible_line)
            row_offset += 1

    def write_at_screen(self, text, pos: tuple[int, int]):
            pos = (int(pos[0]), int(pos[1]))
            text = str(text)
            lines = text.split("\n")
            row_offset = -len(lines) // 2
            for line in lines:
                row = pos[0] + row_offset
                col = pos[1] - len(line) // 2
                if 0 <= row < self.height:
                    visible_start = max(0, -col)
                    visible_end = min(len(line), self.width - 1 - col)
                    visible_line = line[visible_start:visible_end]
                    if visible_line:
                        self.stdscr.addstr(row, max(0, col), visible_line)
                row_offset += 1

    def write_bottom_left(self, text, reverse: bool):
        text = str(text)
        lines = text.split("\n")
        if(reverse):
            lines.reverse()
        row = self.game_height - 3
        for line in lines:
            if line and row > 0:
                self.game_pad.addstr(row, 0, line)
            row -= 1

    def write_bottom_left_screen(self, text, reverse: bool):
            text = str(text)
            lines = text.split("\n")
            if(reverse):
                lines.reverse()
            row = self.height - 3
            for line in lines:
                if line and row > 0:
                    self.stdscr.addstr(row, 0, line)
                row -= 1

    def begin_action(self, action: ScreenAction, duration: float, callback: Callable = None):
        self.elapsed = 0
        self.action_duration = duration
        self.action = action
        self.callback = callback

    def begin_sequence(self, sequence: list[ScreenAction], duration: float, callback: Callable = None):
        self.sequence = sequence
        self.sequence_index = 0
        self.call_action(sequence[self.sequence_index], duration)
        self.callback = callback

    def call_action(self, action: ScreenAction, duration: float):
        match(action):
            case(ScreenAction.OPEN):
                self.open_pad(duration)
            case(ScreenAction.CLOSE):
                self.close_pad(duration)
            case(ScreenAction.BRING):
                self.bring_in_pad(duration)
            case(ScreenAction.SWIPE):
                self.swipe_pad(duration)

    def iterate_sequence(self):
        if self.elapsed >= 1:
            if self.sequence_index < len(self.sequence) - 1:
                self.sequence_index += 1
                callback = self.callback
                self.call_action(self.sequence[self.sequence_index], self.action_duration)
                self.callback = callback
            else:
                self.sequence = None

    def set_background(self, background: str):
        self.background = background

    def update(self, dt: float):
        self.elapsed = min(self.elapsed + (dt / self.action_duration), 1)
        if(self.sequence != None):
            self.iterate_sequence()
        if(self.elapsed >= 1 and self.sequence == None):
            if(self.callback != None):
                callback = self.callback
                self.callback = None
                callback()
        match(self.action):
            case(ScreenAction.OPEN):
                self.iterate_open()
            case(ScreenAction.CLOSE):
                self.iterate_close()
            case(ScreenAction.BRING):
                self.iterate_bring()
            case(ScreenAction.SWIPE):
                self.iterate_swipe()

        self.game_pad.erase()

    def write_to_screen(self):
        self.stdscr.erase()

        self.fill_background(self.background)

        top = max(0, min(self.game_top, self.height - 1))
        left = max(0, min(self.game_left, self.width - 3))
        bottom = max(top + 2, min(self.game_top + self.game_height, self.height - 2))
        right = max(left + 2, min(self.game_left + self.game_width, self.width - 1))

        if(not self.menu):
            for i in range(self.width - 1):
                self.stdscr.addstr(self.height-1, i, "-" if (i < (1-self.game_progress) * self.width) else " ")

            self.stdscr.addstr(0, 0, f"LIVES: {("❤ " * self.lives)}")

            rectangle(self.stdscr, top, left, bottom, right)
            self.stdscr.addstr(top, left, self.game_header)
        self.stdscr.noutrefresh()
        self.game_pad.noutrefresh(top, left, 
                                top+1, left+1, 
                                bottom-1, right-1)
        #DEBUG DISPLAY:
        #self.stdscr.addstr(0, 0, f"")
        #self.stdscr.noutrefresh()
        curses.doupdate()


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

