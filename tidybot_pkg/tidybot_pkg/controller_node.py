#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import numpy as np

class ControllerNode(Node):
    """
    Handles motion control and LiDAR-based obstacle avoidance.
    Acts as a safety layer between the brain and the robot's actuators.
    """
    def __init__(self):
        super().__init__('controller_node')
        
        # Parameters
        self.declare_parameter('safety_distance', 0.3)
        self.safety_dist = self.get_parameter('safety_distance').get_parameter_value().double_value
        
        # State
        self.obstacle_detected = False
        self.obstacle_angle = 0.0
        self.brain_cmd = Twist()
        
        # Subscriptions
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        self.create_subscription(Twist, '/cmd_vel_raw', self.brain_cmd_callback, 10)
        
        # Publishers
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.status_pub = self.create_publisher(String, '/controller/status', 10)
        
        # Timer for control loop
        self.timer = self.create_timer(0.05, self.control_loop)
        
        self.get_logger().info("TidyBot Controller Node Initialized")

    def scan_callback(self, msg):
        # LiDAR scan processing for obstacle avoidance (Level 3)
        # Check front sector (-30 to +30 degrees)
        ranges = np.array(msg.ranges)
        front_sector = ranges[int(len(ranges)*5/12):int(len(ranges)*7/12)] # Approx front 60 deg
        
        min_dist = np.nanmin(front_sector)
        if min_dist < self.safety_dist:
            self.obstacle_detected = True
            self.obstacle_angle = (np.nanargmin(front_sector) - len(front_sector)/2) * msg.angle_increment
        else:
            self.obstacle_detected = False

    def brain_cmd_callback(self, msg):
        self.brain_cmd = msg

    def control_loop(self):
        final_cmd = Twist()
        
        if self.obstacle_detected:
            # Obstacle Avoidance Logic (Level 3)
            # If obstacle in front, stop and turn away
            final_cmd.linear.x = 0.0
            final_cmd.angular.z = 0.5 if self.obstacle_angle < 0 else -0.5
            self.status_pub.publish(String(data="OBSTACLE_AVOIDANCE"))
        else:
            # Pass through brain command
            final_cmd = self.brain_cmd
            self.status_pub.publish(String(data="NORMAL_OPERATION"))
            
        self.cmd_pub.publish(final_cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ControllerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
