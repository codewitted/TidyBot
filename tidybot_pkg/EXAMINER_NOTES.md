# Examiner Benchmark: TidyBot Project

This document provides a concise summary of the benchmark characteristics for the TidyBot coursework.

## 📊 Marking Comparison Notes

| Grade | Benchmark Characteristics |
|-------|--------------------------|
| **1st/Distinction** | - Full implementation of Level 1 and 2.<br>- Robust FSM with recovery logic.<br>- Integrated LiDAR-based obstacle avoidance (Level 3).<br>- Automated metrics and performance evaluation.<br>- Clean, modular, and well-commented code. |
| **2:1** | - Solid implementation of Level 1 and 2.<br>- Basic FSM with some recovery logic.<br>- Good perception and control.<br>- Clear documentation and run instructions. |
| **2:2** | - Functional implementation of Level 1.<br>- Basic reactive behavior (no FSM).<br>- Limited selective clearing (Level 2).<br>- Basic code structure and comments. |
| **Pass** | - Minimal implementation of Level 1.<br>- Basic object detection and pushing.<br>- Minimal documentation and comments. |

## ⚠️ Warning Signs (Weak Submissions)
- Hard-coded color thresholds with no parameterization.
- No recovery logic (robot gets stuck easily).
- Poor code structure (one giant script).
- No metrics or evidence of testing.

## 🧠 System Architecture Explanation

### Node Graph
- `/brain_node`: FSM coordinator.
- `/perception_node`: Color segmentation and target detection.
- `/controller_node`: Motion control and safety layer.
- `/logger_node`: Metrics collection.

### Data Flow
1. `/camera/color/image_raw` -> `/perception_node`
2. `/perception_node` -> `/perception/target_info` -> `/brain_node`
3. `/brain_node` -> `/cmd_vel_raw` -> `/controller_node`
4. `/scan` -> `/controller_node`
5. `/controller_node` -> `/cmd_vel` -> Robot Actuators

### Perception Pipeline
- **ROI Selection:** Focuses on the floor for patch detection and the middle for object detection.
- **Color Segmentation:** Uses HSV thresholding for robust color detection.
- **Contour Analysis:** Identifies the largest bright object as the target.

### Control Strategy
- **P-Control:** Used for smooth alignment and approach.
- **Safety Bubble:** LiDAR-based obstacle avoidance prevents collisions.
- **Recovery Logic:** Backs up and turns if the target is lost or an obstacle is detected.

## 📈 Evaluation Framework
- **Trial Structure:** 10 runs per scenario (Level 1, Level 2, Level 3).
- **Metrics:**
  - **Success Rate:** Percentage of objects cleared.
  - **Time to Clear:** Average time per object.
  - **Recovery Count:** Number of times the robot entered the recovery state.
  - **Collision Count:** Number of times the robot hit a wall or obstacle.
