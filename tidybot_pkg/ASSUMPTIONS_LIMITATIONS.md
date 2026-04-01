# Assumptions and Limitations: TidyBot Benchmark

This document outlines the engineering assumptions and limitations of the TidyBot benchmark implementation.

## 🛠 Engineering Assumptions

1. **Robot Platform:** AgileX Limo with standard ROS2-compatible sensors (RGBD Camera, LiDAR).
2. **Environment:** Flat arena with perimeter walls and coloured floor patches.
3. **Lighting:** Consistent indoor lighting (simulated).
4. **Target Objects:** Brightly coloured boxes (red, blue, green) with distinct HSV values.
5. **Topic Names:**
   - Image: `/camera/color/image_raw`
   - LiDAR: `/scan`
   - Velocity: `/cmd_vel`
6. **ROS2 Version:** Humble or Foxy (Python 3.x).

## ⚠️ Limitations

1. **Color Segmentation:**
   - Static HSV thresholds are used. Adaptive thresholding is not implemented.
   - Multiple objects of the same color on the same patch may confuse the robot.
2. **Obstacle Avoidance (Level 3):**
   - Simple reactive avoidance is implemented. Full path planning (e.g., `nav2`) is not included.
   - The robot may get stuck in complex obstacle configurations.
3. **Pushing Logic:**
   - Simple forward drive for a fixed duration. No feedback on object movement (e.g., optical flow).
   - The robot may push the object into a corner or against a wall.
4. **Recovery Behavior:**
   - Basic back-up and turn. No sophisticated "un-stuck" algorithms.
5. **Real-World Deployment:**
   - Sensor noise and lighting variations may require recalibration of color thresholds.
   - Motor slippage and friction may affect motion control precision.
6. **Evaluation Framework:**
   - Metrics are logged to a JSON file. No real-time visualization of performance data.
