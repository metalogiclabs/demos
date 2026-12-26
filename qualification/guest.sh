#!/bin/sh
export PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t devtmpfs devtmpfs /dev
mkdir -p /dev/shm /run /tmp
mount -t tmpfs tmpfs /dev/shm
ip link set lo up || ifconfig lo up
uname -a
/probe-fast && /probe-off || echo PROBE_FAILED
find /usr /opt -name 'rclpy' -o -name 'setup.sh' -o -name 'librcl.so'
export AMENT_PREFIX_PATH=/usr:/opt/ros/spaceros LD_LIBRARY_PATH=/usr/lib:/opt/ros/spaceros/lib PYTHONPATH=/opt/ros/spaceros/lib/python3.12/site-packages
export ROS_DISTRO=jazzy ROS_VERSION=2 ROS_PYTHON_VERSION=3
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
df -h
export PYTHONDONTWRITEBYTECODE=1
python3 -X faulthandler -u /replay.py || {
    echo CYCLONE_FAILED
    export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
    python3 -X faulthandler -u /replay.py
}
echo ROS_DONE
poweroff -f
