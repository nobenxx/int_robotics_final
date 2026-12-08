import math, sys, curses

import final_game_engine as engine

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from nav_msgs.msg import Odometry
from geometry_msgs.msg import TwistStamped
from std_msgs.msg import String
from irobot_create_msgs.msg import InterfaceButtons
from irobot_create_msgs.msg import HazardDetectionVector
from irobot_create_msgs.msg import IrIntensityVector
from irobot_create_msgs.msg import AudioNote, AudioNoteVector

from robot_pose import RobotPose, odom2pose, turn_from_to


BUMPERS = ["bump_left", "bump_front_left", "bump_front_center",
           "bump_front_right", "bump_right"]
BUTTONS = ["button_1", "button_2", "button_power"]


class RobotInterface(Node):

    def __init__(self, robot_name: str, stdscr):
        super().__init__(f"{robot_name}_GameInterface")

        # Five sensors five subscriptions.
        self.create_subscription(InterfaceButtons, f"{robot_name}/interface_buttons", self._button_callback, qos_profile_sensor_data)
        self.create_subscription(HazardDetectionVector, f"{robot_name}/hazard_detection", self._hazard_callback, qos_profile_sensor_data)
        self.create_subscription(IrIntensityVector, f"{robot_name}/ir_intensity", self._ir_callback, qos_profile_sensor_data)
        self.create_subscription(Odometry, f"{robot_name}/odom", self._odom_callback, qos_profile_sensor_data)
        self.create_subscription(String, f"/{robot_name}_image_label", self._label_callback, qos_profile_sensor_data)
        self.motor_publisher = self.create_publisher(TwistStamped, f"{robot_name}/cmd_vel_stamped", qos_profile_sensor_data)
        self.audio_publisher = self.create_publisher(AudioNoteVector, f"{robot_name}/cmd_audio", 10)

        self._down = {name: False for name in BUMPERS + BUTTONS}
        self._ir = 0.0
        self._pose = None
        self._label = None

        # What things looked like when the current round started.
        # mark() resets all three.
        self._press_log = []
        self._mark_pose = None
        self._mark_ir = 0.0

        self.running = True

        self.engine = engine.GameEngine(stdscr, self)
        self.engine.begin()
        self.fps = 60
        self.timer = self.create_timer(1/self.fps, self.update)

    def update(self):
        self.engine.update(1/self.fps)

    def mark(self):
        """A new round starts. Forget last round's presses and write down
        what the sensors read right now so the _since_mark methods can
        compare"""
        self._press_log = []
        self._mark_pose = self._pose
        self._mark_ir = self._ir


    def feed_key(self, key: str):
        pass


    def ready(self) -> bool:
        return self._pose is not None

    #buttons and bumpers
    def all_buttons(self) -> list[str]:
        return BUTTONS

    def all_bumpers(self) -> list[str]:
        return BUMPERS

    def all_buttons_and_bumpers(self) -> list[str]:
        return BUTTONS + BUMPERS

    def discrete_bumpers(self) -> list[str]:
        return ["bump_left", "bump_right"]

    def is_pressed(self, name: str) -> bool:
        return self._down.get(name, False)

    def get_active_bumpers(self) -> list:
        return [b for b in BUMPERS if self._down[b]]

    def presses_since_mark(self) -> list:
        return list(self._press_log)

    def press_count(self, name: str) -> int:
        return self._press_log.count(name)

    def any_bumper_hit(self) -> bool:
        return any(p in BUMPERS for p in self._press_log)

    #  ir

    def get_ir_value(self) -> float:
        return self._ir

    def ir_change_since_mark(self) -> float:
        return abs(self._ir - self._mark_ir)

    #camera

    def image_label(self) -> str:

        return self._label

    def play_note(self, frequency: int, duration: float):
        message = AudioNoteVector()
        note = AudioNote()
        note.frequency = frequency
        duration_ns = int(duration * 1_000_000_000)
        note.max_runtime.sec, note.max_runtime.nanosec = divmod(duration_ns, 1_000_000_000)
        message.notes.append(note)
        self.audio_publisher.publish(message)

    def play_notes(self, notes: list[tuple[int, float]]):
        message = AudioNoteVector()
        for frequency, duration in notes:
            note = AudioNote()
            note.frequency = frequency
            duration_ns = int(duration * 1_000_000_000)
            note.max_runtime.sec, note.max_runtime.nanosec = divmod(duration_ns, 1_000_000_000)
            message.notes.append(note)
        self.audio_publisher.publish(message)

    def publish_twist(self, linear_x: float, angular_z: float):
        linear_x = float(linear_x)
        angular_z = float(angular_z)
        message = TwistStamped()
        message.header.frame_id = "base_link"
        message.header.stamp = self.get_clock().now().to_msg()
        message.twist.linear.x = linear_x
        message.twist.angular.z = angular_z
        self.motor_publisher.publish(message)

    #odometry

    def get_pose(self) -> RobotPose:
        return self._pose

    def distance_since_mark(self) -> float:
        if self._pose is None or self._mark_pose is None:
            return 0.0
        return self._pose.distance_to(self._mark_pose.x, self._mark_pose.y)

    def degrees_turned_since_mark(self) -> float:
        if self._pose is None or self._mark_pose is None:
            return 0.0
        return math.degrees(turn_from_to(self._mark_pose.theta, self._pose.theta))

    #callbacks


    def _register(self, name: str, down: bool):
        if down and not self._down[name]:
            self._press_log.append(name)
        self._down[name] = down

    def _button_callback(self, msg: InterfaceButtons):
        self._register("button_1", msg.button_1.is_pressed)
        self._register("button_2", msg.button_2.is_pressed)
        self._register("button_power", msg.button_power.is_pressed)

    def _hazard_callback(self, msg: HazardDetectionVector):
        # type > 0 keeps real hazards and drops the backup-limit entries.
        hit = {d.header.frame_id for d in msg.detections if d.type > 0}
        for b in BUMPERS:
            self._register(b, b in hit)

    def _ir_callback(self, msg: IrIntensityVector):
        if len(msg.readings) > 0:
            self._ir = float(max(r.value for r in msg.readings))

    def _odom_callback(self, msg: Odometry):
        self._pose = odom2pose(msg)
        if self._mark_pose is None:
            self._mark_pose = self._pose

    def _label_callback(self, msg: String):
        self._label = msg.data.split('/')[-1]

    def process_keystroke(self, key:str):
        if(self.engine != None):
            self.engine.process_keystroke(key)




def main(stdscr):
    rclpy.init()
    node = RobotInterface(sys.argv[1], stdscr)
    curses.cbreak()
    stdscr.nodelay(True)
    stdscr.clear()

    while node.running:
        try:
            k = stdscr.getch()
            if k != -1:
                k = chr(k)
                stdscr.addstr(2, 0, k)
                node.process_keystroke(k)

            rclpy.spin_once(node, timeout_sec=0.0)
        except curses.error as e:
            if str(e) != 'no input':
                stdscr.addstr(0, 0, traceback.format_exc())
        
    rclpy.shutdown()
    node.destroy_node()
    curses.nocbreak()
    curses.echo()
    stdscr.refresh()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 final_project_interface.py robot_name")
    else:
        curses.wrapper(main)
