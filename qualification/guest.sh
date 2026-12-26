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
export AMENT_PREFIX_PATH=/usr:/opt/ros/jazzy LD_LIBRARY_PATH=/usr/lib:/opt/ros/jazzy/lib PYTHONPATH=/opt/ros/jazzy/lib/python3.12/site-packages
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
python3 -u /replay.py
echo ROS_DONE
poweroff -f
