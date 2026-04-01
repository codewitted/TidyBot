#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Int32
from geometry_msgs.msg import Twist
from enum import Enum
import time

class State(Enum):
    SEARCHING = 1
    APPROACHING = 2
    ALIGNING = 3
    PUSHING = 4
    VERIFYING = 5
    RECOVERING = 6
    STUCK = 7

class BrainNode(Node):
    """
    Main coordinator for the TidyBot system.
    Implements a Finite State Machine (FSM) to manage robot behavior.
    """
    def __init__(self):
        super().__init__('brain_node')
        
        # Parameters
        self.declare_parameter('complexity_level', 1)
        self.level = self.get_parameter('complexity_level').get_parameter_value().integer_value
        
        # State
        self.state = State.SEARCHING
        self.target_found = False
        self.target_distance = 0.0
        self.target_angle = 0.0
        self.target_color = ""
        self.patch_color = ""
        
        # Subscriptions
        self.create_subscription(String, '/perception/target_info', self.target_callback, 10)
        self.create_subscription(String, '/perception/patch_info', self.patch_callback, 10)
        
        # Publishers
        self.state_pub = self.create_publisher(String, '/brain/state', 10)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # Timer for FSM loop
        self.timer = self.create_timer(0.1, self.fsm_loop)
        
        self.get_logger().info(f"TidyBot Brain Initialized for Level {self.level}")

    def target_callback(self, msg):
        # Target info format: "color:blue,dist:1.2,angle:0.1"
        data = dict(item.split(':') for item in msg.data.split(','))
        self.target_color = data.get('color', '')
        self.target_distance = float(data.get('dist', 0.0))
        self.target_angle = float(data.get('angle', 0.0))
        self.target_found = True if self.target_color else False

    def patch_callback(self, msg):
        self.patch_color = msg.data

    def fsm_loop(self):
        msg = String()
        msg.data = self.state.name
        self.state_pub.publish(msg)
        
        if self.state == State.SEARCHING:
            self.do_search()
        elif self.state == State.APPROACHING:
            self.do_approach()
        elif self.state == State.ALIGNING:
            self.do_align()
        elif self.state == State.PUSHING:
            self.do_push()
        elif self.state == State.VERIFYING:
            self.do_verify()
        elif self.state == State.RECOVERING:
            self.do_recover()

    def do_search(self):
        if self.target_found:
            # Level 2 check: Only blue objects on red patch
            if self.level >= 2:
                if self.target_color == 'blue' and self.patch_color == 'red':
                    self.state = State.APPROACHING
            else:
                self.state = State.APPROACHING
        else:
            # Rotate slowly to find target
            twist = Twist()
            twist.angular.z = 0.5
            self.cmd_pub.publish(twist)

    def do_approach(self):
        if not self.target_found:
            self.state = State.SEARCHING
            return
            
        if self.target_distance < 0.3:
            self.state = State.ALIGNING
        else:
            twist = Twist()
            twist.linear.x = 0.2
            twist.angular.z = -self.target_angle * 1.5 # Simple P-control
            self.cmd_pub.publish(twist)

    def do_align(self):
        # Precise alignment before pushing
        if abs(self.target_angle) < 0.05:
            self.state = State.PUSHING
            self.push_start_time = time.time()
        else:
            twist = Twist()
            twist.angular.z = -self.target_angle * 2.0
            self.cmd_pub.publish(twist)

    def do_push(self):
        # Push for 3 seconds or until target lost (cleared)
        if time.time() - self.push_start_time > 3.0:
            self.state = State.VERIFYING
        else:
            twist = Twist()
            twist.linear.x = 0.4
            self.cmd_pub.publish(twist)

    def do_verify(self):
        # Back up and check if patch is clear
        twist = Twist()
        twist.linear.x = -0.2
        self.cmd_pub.publish(twist)
        time.sleep(1.0) # Simple wait
        self.state = State.SEARCHING

    def do_recover(self):
        # Simple recovery: back up and turn
        twist = Twist()
        twist.linear.x = -0.2
        twist.angular.z = 0.5
        self.cmd_pub.publish(twist)
        time.sleep(2.0)
        self.state = State.SEARCHING

def main(args=None):
    rclpy.init(args=args)
    node = BrainNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
