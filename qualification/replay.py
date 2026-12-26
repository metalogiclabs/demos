import ctypes as c
import rclpy
from nav_msgs.msg import Odometry
from time import monotonic

rclpy.init()
tx = rclpy.create_node('position')
rx = rclpy.create_node('monitor')
topic = '/model/curiosity_mars_rover/odometry'
pub = tx.create_publisher(Odometry, topic, 10)
seen = []
sub = rx.create_subscription(Odometry, topic, lambda m: seen.append(m.pose.pose.position.x), 10)
deadline = monotonic() + 20
while not pub.get_subscription_count():
    assert monotonic() < deadline
    rclpy.spin_once(rx, timeout_sec=0.1)
for mode in ('fast', 'off'):
    lib = c.CDLL('/'+mode+'.so')
    lib.position.argtypes = [c.c_double]*3
    lib.position.restype = c.c_double
    lib.alarm_bit.argtypes = [c.c_double]
    x = lib.position(-0.5000000000000001, -1.0000000000000002, 2.)
    for v in (x, 2.5, 2.5000000000000004, -2.5000000000000004, -2.5):
        m = Odometry()
        m.pose.pose.position.x = v
        pub.publish(m)
        rclpy.spin_once(rx, timeout_sec=5)
        assert seen == [v], seen
        bit = lib.alarm_bit(seen.pop())
        print(mode, v.hex(), bit)
        assert bit == (abs(v)>2.5)
    assert x == (2.5 if mode=='off' or __import__('os').uname().machine=='x86_64' else 2.5000000000000004)
rclpy.shutdown()
print('ROS_PASS')
