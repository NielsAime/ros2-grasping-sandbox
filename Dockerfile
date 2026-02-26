
FROM osrf/ros:humble-desktop


ENV DEBIAN_FRONTEND=noninteractive


RUN apt-get update && apt-get install -y \
    python3-pip \
    git \
    wget \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-moveit \
    ros-humble-moveit-setup-assistant \
    ros-humble-rmw-cyclonedds-cpp \
    && rm -rf /var/lib/apt/lists/*


RUN pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
RUN pip3 install "numpy<2" open3d transformers opencv-python


ENV RMW_IMPLEMENTATION=rmw_cyclonedds_cpp


RUN useradd -ms /bin/bash rosuser
RUN echo "rosuser ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

USER rosuser
WORKDIR /home/rosuser/ros2_ws


RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc