import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import time
from .perception_utils import TidyPerception

class TidyBotNode(Node):
    """
    Main TidyBot Node implementing a Finite State Machine (FSM).
    """
    def __init__(self):
        super().__init__('tidybot_node')
        
        # 1. Parameters (allows tuning without recompiling)
        self.declare_parameter('level', 2) # Default to Level 2
        self.level = self.get_parameter('level').value
        
        # HSV Thresholds (Tuned for the Gazebo environment)
        self.thresholds = {
            'blue': {'min': [100, 150, 50], 'max': [140, 255, 255]},
            'red':  {'min': [0, 150, 50],   'max': [10, 255, 255]}
        }
        self.perception = TidyPerception(self.thresholds)
        self.bridge = CvBridge()

        # 2. State Machine Variables
        self.state = "SEARCH"
        self.target_x = None
        self.img_width = 640 # Default
        self.obstacle_nearby = False
        self.push_start_time = 0.0

        # 3. ROS Interfaces
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Image, '/camera/color/image_raw', self.image_callback, 10)
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        
        # Main control loop (10Hz)
        self.create_timer(0.1, self.control_loop)
        self.get_logger().info(f"TidyBot started at Level {self.level}")

    def scan_callback(self, msg):
        # Level 3: Simple obstacle avoidance
        # Check front sector (approx 40 degrees)
        # Assuming 360 degree scan, front is around index 0 and end
        front_ranges = [r for r in msg.ranges[0:20] if r > 0.1] + \
                       [r for r in msg.ranges[-20:] if r > 0.1]
        
        if front_ranges:
            min_range = min(front_ranges)
            self.obstacle_nearby = min_range < 0.5
        else:
            self.obstacle_nearby = False

    def image_callback(self, msg):
        try:
            cv_img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            hsv_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
            self.img_width = cv_img.shape[1]
            
            # Level 2 Logic: Find Blue object on Red patch
            if self.level >= 2:
                res = self.perception.find_target(hsv_img, 'blue', 'red')
            else:
                res = self.perception.find_target(hsv_img, 'blue') # Level 1

            if res:
                self.target_x = res[0]
            else:
                self.target_x = None
        except Exception as e:
            self.get_logger().error(f"Image processing error: {str(e)}")

    def control_loop(self):
        twist = Twist()

        # Global Safety Override (Level 3 awareness)
        if self.obstacle_nearby and self.state != "PUSH":
            self.state = "RECOVER"

        if self.state == "SEARCH":
            # Spin slowly to find target
            twist.angular.z = 0.5
            if self.target_x is not None:
                self.get_logger().info("Target found! Approaching...")
                self.state = "APPROACH"

        elif self.state == "APPROACH":
            if self.target_x is None:
                self.state = "SEARCH"
            else:
                # Proportional steering to center the object
                error = (self.img_width / 2) - self.target_x
                twist.linear.x = 0.15
                twist.angular.z = (error / self.img_width) * 2.5
                
                # If centered and close (simulated distance check via area/logic)
                # For benchmark, we transition to PUSH when centered enough
                if abs(error) < 20:
                    self.get_logger().info("Aligned! Starting push...")
                    self.state = "PUSH"
                    self.push_start_time = time.time()

        elif self.state == "PUSH":
            # Drive forward blindly for 3 seconds to ensure it's off the patch
            if time.time() - self.push_start_time > 3.0:
                self.state = "RECOVER"
            else:
                twist.linear.x = 0.3
                twist.angular.z = 0.0

        elif self.state == "RECOVER":
            # Back up and turn to avoid getting stuck
            twist.linear.x = -0.15
            twist.angular.z = 0.7
            self.cmd_pub.publish(twist)
            # Transition back to search after a short burst
            time.sleep(1.0) # Blocking sleep for simplicity in student code
            self.state = "SEARCH"

        self.cmd_pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = TidyBotNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
