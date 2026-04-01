#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np

class PerceptionNode(Node):
    """
    Handles image processing for object and patch detection.
    Uses OpenCV for color segmentation and contour analysis.
    """
    def __init__(self):
        super().__init__('perception_node')
        
        # Parameters
        self.declare_parameter('color_thresholds', {
            'blue': [100, 150, 0, 140, 255, 255], # HSV: minH, minS, minV, maxH, maxS, maxV
            'red': [0, 150, 50, 10, 255, 255],
            'green': [40, 100, 50, 80, 255, 255]
        })
        
        self.bridge = CvBridge()
        
        # Subscriptions
        self.create_subscription(Image, '/camera/color/image_raw', self.image_callback, 10)
        
        # Publishers
        self.target_pub = self.create_publisher(String, '/perception/target_info', 10)
        self.patch_pub = self.create_publisher(String, '/perception/patch_info', 10)
        self.debug_pub = self.create_publisher(Image, '/perception/debug_image', 10)
        
        self.get_logger().info("TidyBot Perception Node Initialized")

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            
            # 1. Detect Patch (Floor)
            # Assuming patch is in lower half of image
            patch_color = self.detect_patch(hsv_image)
            self.patch_pub.publish(String(data=patch_color))
            
            # 2. Detect Target (Box)
            target_info = self.detect_target(hsv_image, cv_image)
            self.target_pub.publish(String(data=target_info))
            
            # 3. Debug Image
            debug_msg = self.bridge.cv2_to_imgmsg(cv_image, "bgr8")
            self.debug_pub.publish(debug_msg)
            
        except Exception as e:
            self.get_logger().error(f"Perception Error: {str(e)}")

    def detect_patch(self, hsv):
        # ROI for floor detection (bottom 1/3 of image)
        h, w, _ = hsv.shape
        roi = hsv[int(2*h/3):h, 0:w]
        
        # Simple color check for red/blue/green patches
        # For simplicity, we just check which color mask has most pixels
        colors = ['red', 'blue', 'green']
        max_pixels = 0
        detected_color = ""
        
        for color in colors:
            mask = cv2.inRange(roi, np.array([0, 100, 50]), np.array([10, 255, 255])) # Red example
            # In real implementation, use thresholds from parameters
            pixels = cv2.countNonZero(mask)
            if pixels > max_pixels and pixels > 1000:
                max_pixels = pixels
                detected_color = color
        
        return detected_color

    def detect_target(self, hsv, bgr):
        # ROI for object detection (middle half of image)
        h, w, _ = hsv.shape
        roi = hsv[int(h/3):int(2*h/3), 0:w]
        
        # Target detection logic: find largest contour of a bright color
        # For Level 2, we specifically look for blue
        target_color = 'blue'
        mask = cv2.inRange(roi, np.array([100, 150, 0]), np.array([140, 255, 255]))
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest) > 500:
                M = cv2.moments(largest)
                cx = int(M['m10']/M['m00'])
                cy = int(M['m01']/M['m00'])
                
                # Calculate angle and distance (approximate)
                angle = (cx - w/2) / (w/2) # Normalized angle -1.0 to 1.0
                dist = 1.0 / (cv2.contourArea(largest) ** 0.5) * 10.0 # Heuristic distance
                
                # Draw on debug image
                cv2.circle(bgr, (cx, cy + int(h/3)), 10, (0, 255, 0), -1)
                
                return f"color:{target_color},dist:{dist:.2f},angle:{angle:.2f}"
        
        return ""

def main(args=None):
    rclpy.init(args=args)
    node = PerceptionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
