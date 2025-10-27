# Multi-Bin Fill % from a Single Overhead Depth Camera (ROS 2 Humble + Gazebo)

This project simulates an overhead **depth camera** looking down at multiple waste bins in Gazebo.
A ROS 2 node computes the **fill percentage per bin** by taking the median depth inside each bin's ROI.

Works on **Ubuntu 22.04** and **Windows 11/10 via WSL2**.

---

## Quick Start (Ubuntu/WSL)

```bash
# 0) Prereqs
sudo apt update
sudo apt install -y curl gnupg lsb-release

# ROS2 repo & keys
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list

sudo apt update
sudo apt install -y ros-humble-desktop ros-humble-gazebo-ros-pkgs     ros-humble-image-transport ros-humble-cv-bridge     python3-opencv python3-numpy rqt-image-view

echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc

# 1) Build the workspace
cd ros2_ws
colcon build --symlink-install
source install/setup.bash

# 2) Run Gazebo + node
ros2 launch multi_bin_depth_cam demo.launch.py

# 3) In a new terminal (after sourcing)
ros2 topic echo /bins/A/fill_pct
ros2 run rqt_image_view rqt_image_view  # choose /camera/depth/image_raw
```

### WSL Notes
- **Windows 11 (WSLg)**: GUI windows should appear automatically.
- **Windows 10**: start an X server (e.g., VcXsrv), then in WSL set:
  ```bash
  export DISPLAY=$(grep -m1 nameserver /etc/resolv.conf | awk '{print $2}'):0
  ```

---

## Calibrate (recommended)
1. With bins empty, note the median depth **inside each ROI** → `d_empty`.
2. Place a flat board at **rim height** (or spawn a thin box to that Z) → `d_rim`.
3. Put `d_empty`/`d_rim` **per bin** into `config/bin_layout.yaml` and relaunch.

---

## Project Structure
```
ros2_ws/
  src/multi_bin_depth_cam/
    multi_bin_depth_cam/multi_bin_node.py   # depth → fill% publisher per bin
    worlds/bins_depth_world.world           # Gazebo world with 3 bins + depth cam
    config/bin_layout.yaml                  # ROIs and dims (edit ROIs after first run)
    launch/demo.launch.py                   # starts Gazebo + node
    setup.py, setup.cfg, package.xml, resource/
```

---

## Next Steps
- Add **confidence** metric per bin (valid pixels).
- Publish **liters** using bin geometry (rectangular/cylindrical).
- Bridge to **Kafka/MQTT** → **Databricks** Autoloader/Delta.
- Port to **real camera** (Azure Kinect / D435 / OAK-D ToF): keep same topics, re-calibrate.
