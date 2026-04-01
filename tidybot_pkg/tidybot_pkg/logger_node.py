#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Int32
import time
import json
import os

class LoggerNode(Node):
    """
    Collects performance metrics for evaluation.
    Tracks success rates, time to clear, and recovery events.
    """
    def __init__(self):
        super().__init__('logger_node')
        
        # Parameters
        self.declare_parameter('log_file', 'tidybot_metrics.json')
        self.log_file = self.get_parameter('log_file').get_parameter_value().string_value
        
        # Metrics
        self.metrics = {
            'start_time': time.time(),
            'total_runs': 0,
            'successful_clears': 0,
            'recovery_events': 0,
            'obstacle_collisions': 0,
            'time_per_clear': []
        }
        
        # State
        self.last_state = ""
        self.clear_start_time = 0.0
        
        # Subscriptions
        self.create_subscription(String, '/brain/state', self.state_callback, 10)
        self.create_subscription(String, '/controller/status', self.status_callback, 10)
        
        # Timer for periodic logging
        self.timer = self.create_timer(5.0, self.save_metrics)
        
        self.get_logger().info("TidyBot Logger Node Initialized")

    def state_callback(self, msg):
        current_state = msg.data
        
        # Track transitions
        if current_state == 'APPROACHING' and self.last_state == 'SEARCHING':
            self.clear_start_time = time.time()
        
        if current_state == 'VERIFYING' and self.last_state == 'PUSHING':
            # Assume success for now (Level 1/2)
            self.metrics['successful_clears'] += 1
            self.metrics['time_per_clear'].append(time.time() - self.clear_start_time)
            self.get_logger().info(f"Clear Successful! Time: {self.metrics['time_per_clear'][-1]:.2f}s")
            
        if current_state == 'RECOVERING':
            self.metrics['recovery_events'] += 1
            
        self.last_state = current_state

    def status_callback(self, msg):
        if msg.data == 'OBSTACLE_AVOIDANCE':
            # This counts as a near-collision or avoidance event
            pass

    def save_metrics(self):
        # Save metrics to JSON for evaluation
        try:
            with open(self.log_file, 'w') as f:
                json.dump(self.metrics, f, indent=4)
        except Exception as e:
            self.get_logger().error(f"Failed to save metrics: {str(e)}")

def main(args=None):
    rclpy.init(args=args)
    node = LoggerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
