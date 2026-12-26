#!/bin/sh
export PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t devtmpfs devtmpfs /dev
mkdir -p /dev/shm /run /tmp
mount -t tmpfs tmpfs /dev/shm
ip link set lo up || ifconfig lo up
uname -a
for mode in original repaired; do
    echo "BEGIN $mode"
    /$mode < /inputs || exit 1
    echo "END $mode"
done
poweroff -f
