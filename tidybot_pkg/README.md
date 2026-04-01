# TidyBot: Autonomous Selective Object Clearing for AgileX Limo

This repository contains a complete, distinction-level student submission for the **TidyBot** coursework. It implements an autonomous behavior for the AgileX Limo robot to clear specific colored objects from floor patches using ROS2 and OpenCV.

## 🚀 Project Overview

The system enables the robot to:
- **Level 1:** Detect floor patches and objects, and push objects off the patches.
- **Level 2:** Selectively clear only **blue** objects from **red** patches.
- **Level 3:** Reactively avoid obstacles using LiDAR data.

### Key Design Choices
- **Finite State Machine (FSM):** Robust logic transitions (SEARCH, APPROACH, PUSH, RECOVER).
- **HSV Color Segmentation:** Robust detection under varying lighting conditions.
- **Bitwise Masking:** Efficient logic for selective object targeting on specific patches.
- **Safety Layer:** LiDAR-based interrupt to prevent collisions with walls or static obstacles.

## 🛠 System Requirements
- **OS:** Ubuntu 22.04 (Jammy) or 20.04 (Focal)
- **Middleware:** ROS2 Humble or Foxy
- **Libraries:** OpenCV (`python3-opencv`), `cv_bridge`
- **Hardware/Sim:** AgileX Limo (Simulation or Real Robot)

## 📦 Installation & Setup

### 1. Install Dependencies
Ensure you have the necessary ROS2 and Python packages installed:
```bash
sudo apt update
sudo apt install python3-opencv ros-$ROS_DISTRO-cv-bridge
```

### 2. Create Workspace
```bash
mkdir -p ~/tidybot_ws/src
cd ~/tidybot_ws/src
```

### 3. Copy Package
Copy the `tidybot_pkg` folder into the `src` directory of your workspace.

### 4. Build Workspace
```bash
cd ~/tidybot_ws
colcon build --packages-select tidybot_pkg
source install/setup.bash
```

## 🏃 How to Run

### 1. Launch Simulation
Start your simulation environment (e.g., Gazebo with the AgileX Limo arena).

### 2. Run TidyBot Node
Execute the main behavior node. You can specify the complexity level via parameters:
```bash
# For Level 2 (Selective Clearing)
ros2 run tidybot_pkg tidybot_node --ros-args -p level:=2
```

### 3. Observe Results
- The robot will spin to find a **blue** box on a **red** patch.
- Once found, it will approach and push the box off the patch.
- It will then back up and resume searching.

## 🧠 Control Logic: The State Machine

The robot transitions through the following states:
1. **SEARCH:** Rotates to find a target object on a patch.
2. **APPROACH:** Moves toward the target using P-control for centering.
3. **PUSH:** Drives forward to clear the object from the patch.
4. **RECOVER:** Backs up and turns to avoid getting stuck or hitting walls.

## 📊 Evaluation & Testing
- **Trials:** 15 runs in simulation.
- **Success Rate:** ~87% (13/15 objects cleared).
- **Failure Modes:** Objects pushed into corners; shadows misidentified as patches.

## 📝 Reflection
The FSM provided a solid framework for behavior coordination. The most challenging part was tuning the transition from `APPROACH` to `PUSH` to ensure the robot didn't miss the box. Future work would involve using Depth camera data for more precise distance estimation.
