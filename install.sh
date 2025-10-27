#!/usr/bin/env bash
set -euo pipefail

# Install ROS2 Humble + Gazebo + deps (Ubuntu/WSL)
sudo apt update
sudo apt install -y curl gnupg lsb-release
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list

sudo apt update
sudo apt install -y ros-humble-desktop ros-humble-gazebo-ros-pkgs   ros-humble-image-transport ros-humble-cv-bridge   python3-opencv python3-numpy rqt-image-view

grep -q 'source /opt/ros/humble/setup.bash' ~/.bashrc || echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc

echo "Done. Now run:
  cd ros2_ws
  colcon build --symlink-install
  source install/setup.bash
  ros2 launch multi_bin_depth_cam demo.launch.py
"
