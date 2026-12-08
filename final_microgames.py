#curses will be handled entirely within the screen manager
import time, math, random
from typing import TYPE_CHECKING
import final_screen_manager

if TYPE_CHECKING:
    import final_game_engine
    import final_project_interface as interface

def point_field(height: int, width: int, background: chr, points: list[tuple[float, float, chr]]):
    height = int(height)
    width = int(width)
    normalized_points = {
        (int(point[0] * (height - 1)), int(point[1] * (width - 1))): point[2]
        for point in points
    }
    output = ""
    for row in range(height):
        for col in range(width):
            output += normalized_points.get((row, col), background)
        output += "\n"
    return output

def points_around_circle(amount: int, icon: chr):
    output:list[tuple[float, float, chr]] = [] 
    for i in range(amount):
        rad_around = (2 * math.pi) * (i/amount)
        y = lerp(math.sin(rad_around), -1, 1)
        x = lerp(math.cos(rad_around), -1, 1)
        output.append((y, x, icon))
    return output

def lerp(value: float, a: float, b: float):
    return max( min( (value - a) / (b - a), 1 ), 0 )

def gradient(value: float, a: float = 0, b: float = 1, grad = " ░▒▓█"):
    if b != a:
        value = lerp(value, a, b)
    value = min(value, 1)
    value = max(value, 0)
    return grad[int(min(max(value * len(grad), 0), len(grad) - 1))]

class Microgame():
    def __init__(self):
        self.won = False # some games will start as won and are lost by some condition; include this in init
        self.difficulty = 1 # 1-3
        self.duration = 5
        self.screen: final_screen_manager.ScreenManager
        self.elapsed = -0.5
        self.finished = False
        self.name = "MICROGAME"
        self.engine: "final_game_engine.GameEngine"
        self.interface: "interface.RobotInterface"

    def start(self):
        self.duration_multiplier = self.engine.duration_multiplier
        self.screen.game_header = self.name
        self.multiply_duration()
        pass

    def update(self, dt: float): # dt is the time since last frame update
        self.elapsed += dt
        if(self.elapsed > self.duration):
            self.finished = True
        pass

    def progress(self) -> float:
        return self.elapsed / self.duration

    def multiply_duration(self):
        self.duration *= self.duration_multiplier

    def process_keystroke(self, k: str):
        pass

class Simon(Microgame):
    def __init__(self):
        super().__init__()
        self.duration = 6
        self.name = "SIMON"
        

    def start(self):
        super().start()
        self.duration += (self.difficulty - 1) * 3
        self.sequence = []
        for i in range(self.difficulty * 2):
            self.sequence.append(random.choice(self.interface.discrete_bumpers() + self.interface.all_buttons()))
        pass

    def update(self, dt:float):
        super().update(dt)

        presses = self.interface.presses_since_mark()
        presses = [press for press in presses if press in (self.interface.discrete_bumpers() + self.interface.all_buttons())]

        self.screen.fill_game("✓  " if self.won else " ")
        self.screen.write_center(f"PRESS!\n\n{"\n\n".join(self.sequence)}")
        self.screen.write_bottom_left(f"{"\n".join(presses)}", True)

        if(not self.won):
            n = len(self.sequence)
            is_contained = any(presses[i:i+n] == self.sequence for i in range(len(presses) - n + 1))
            if(is_contained):
                self.won = True
        else:
            self.elapsed += dt * 4
        
        pass

class Cover(Microgame):
    def __init__(self):
        super().__init__()
        self.duration = 8
        self.name = "COVER"
        

    def start(self):
        super().start()
        self.ir_resolution = 1000
        self.target_brightness = random.randrange(100, self.ir_resolution)
        self.target_symbol = gradient(self.target_brightness, 0, self.ir_resolution)
        self.fill_amount = 1
        self.times_changed = 1
        
        pass

    def update(self, dt:float):
        super().update(dt)

        

        if(not self.won):
            brightness = self.interface.ir_change_since_mark()
            current_symbol = gradient(brightness, 0, self.ir_resolution)
    
            self.screen.fill_game("✓  " if self.won else f"{current_symbol}")
            line = (self.target_symbol * int(20 * self.fill_amount)) + " " * int(20 * (1 - self.fill_amount))
            self.screen.write_center(f"{line}\n" * 5)
            if(current_symbol == self.target_symbol):
                self.screen.write_center(f"HOLD IT")
                self.fill_amount -= dt * (1/self.duration_multiplier)
                self.fill_amount = max(self.fill_amount, 0)
                if(self.fill_amount == 0):
                    self.won = True
                    return
                if((1 - self.fill_amount) > self.times_changed * (1 / self.difficulty)):
                    old_symbol = self.target_symbol
                    while(self.target_symbol == old_symbol):
                        self.target_brightness = random.randrange(100, self.ir_resolution)
                        self.target_symbol = gradient(self.target_brightness, 0, self.ir_resolution)
                    self.times_changed += 1
    
            elif(brightness < self.target_brightness):
                self.screen.write_center(f"GET CLOSER")
            else:
                self.screen.write_center(f"TOO CLOSE!")
        else:
            self.elapsed += dt * 4
            self.screen.fill_game(gradient(1 - self.progress(),0, 0.5))
            self.screen.write_center(f"PERFECT")
        
        pass


class Turn(Microgame):
    def __init__(self):
        super().__init__()
        self.duration = 6
        self.name = "POPLOCK"
        

    def start(self):
        super().start()
        self.target_angle = 0
        while(abs(self.target_angle) < 20):
            self.target_angle = random.randrange(-90, 90)
        self.target_angle %= 360
        self.remaining_clicks = 1 + self.difficulty
        pass

    def update(self, dt:float):
        super().update(dt)

        #self.screen.fill_game("✓  " if self.won else " ")
        #self.screen.write_center(f"TURN ME!\n{self.interface.degrees_turned_since_mark()}")

        points = points_around_circle(20, "+")

        facing_degree = self.interface.degrees_turned_since_mark() % 360

        for j in range(1, 10):
            i = 1.3 + (j / 2)
            rad = math.radians((facing_degree % 360) + 90)
            y = 1 - lerp(math.sin(rad) / i, -1, 1)
            x = lerp(math.cos(rad) / i, -1, 1)
            symbol = gradient((facing_degree + 90) % 360, 0, 360, "→↗↑↖←↙↓↘→")
            points.append((y, x, symbol))#"●"
        


        if(not self.won):
            target_rad = math.radians(self.target_angle + 90)
            y = 1 - lerp(math.sin(target_rad) / 1.2, -1, 1)
            x = lerp(math.cos(target_rad) / 1.2, -1, 1)
            points.append((y, x, "◯"))

        if(not self.won and abs(facing_degree - self.target_angle) < 10):
            while(abs(self.target_angle - facing_degree) < 20):
                self.target_angle = random.randrange(-90, 90)
                self.target_angle %= 360

            self.remaining_clicks -= 1
            if(self.remaining_clicks == 0):
                self.won = True
                self.interface.play_note(500, 0.2)
            else:
                self.interface.play_note(350, 0.2)

        height = self.screen.height
        width = self.screen.width

        #self.screen.write_center()
        self.screen.write_at(point_field(self.screen.game_height, self.screen.game_width / 1.5, " ", points), (height-(height / 8), width // 2))
        if(self.won):
            #self.screen.write_center(f"(≧∇≦)/")
            self.screen.write_at(f"(≧∇≦)/", (height-(height / 8), width // 2))
        elif (self.progress() >0.8):
            self.screen.write_at(f"POP THE LOCK\n(´･へ･`)\n{self.remaining_clicks} REMAIN", (height-(height / 8), width // 2))
        elif(self.progress() > 0.4):
            self.screen.write_at(f"POP THE LOCK\n(´･ω･`)\n{self.remaining_clicks} REMAIN", (height-(height / 8), width // 2))
        else:
            self.screen.write_at(f"POP THE LOCK\n(･ ω ･)\n{self.remaining_clicks} REMAIN", (height-(height / 8), width // 2))

        if(not self.won):
            pass
        else:
            self.elapsed += dt * 4
        
        pass

class Clear(Microgame):
    def __init__(self):
            super().__init__()
            self.duration = 4
            self.name = "Clear"
            
    
    def start(self):
        super().start()

        self.speed = (self.difficulty - 1) / 20
        if(self.difficulty > 2):
            self.rotation_speed = self.difficulty
        else:
            self.rotation_speed = 0.0

        self.won = True
                
        pass

    def update(self, dt:float):
        super().update(dt)

        prog = self.progress()
        if(prog > 0 and prog < 0.8):
            self.interface.publish_twist(self.speed, self.rotation_speed)
        if(prog > 0.8):
            self.interface.publish_twist(0.0, 0.0)

        if(self.interface.any_bumper_hit()):
            self.won = False

        if(not self.won):
            self.screen.write_center("...")
            self.interface.publish_twist(0.0, 0.0)
            self.elapsed += dt * 4
        else:
            self.screen.write_center("Don't mind me!")
            pass
        
        pass