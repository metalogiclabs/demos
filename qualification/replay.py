import os
import ctypes as c
import rclpy
from nav_msgs.msg import Odometry
from time import monotonic

print("init")
rclpy.init()
tx = rclpy.create_node('position')
rx = rclpy.create_node('monitor')
print("nodes")
topic = '/model/curiosity_mars_rover/odometry'
pub = tx.create_publisher(Odometry, topic, 10)
seen = []
sub = rx.create_subscription(Odometry, topic, lambda m: seen.append(m.pose.pose.position.x), 10)
deadline = monotonic() + 20
while not pub.get_subscription_count():
    assert monotonic() < deadline
    rclpy.spin_once(rx, timeout_sec=0.1)

def deliver(lib, v):
    m = Odometry()
    m.pose.pose.position.x = v
    if not bits: print("publish")
    pub.publish(m)
    end = monotonic() + 10
    while not seen:
        assert monotonic() < end
        rclpy.spin_once(rx, timeout_sec=0.1)
    assert seen == [v], seen
    if not bits: print("received")
    bit = lib.alarm_bit(seen.pop())
    assert bit == (abs(v) > 2.5)
    return bit

def local_step(lib):
    lib.bound_step.restype = c.c_void_p
    return lib.bound_step() == c.cast(lib.step, c.c_void_p).value

print("default binding local", local_step(c.CDLL('/default.so')))
cases = [tuple(map(float.fromhex, line.split())) for line in open('/cases.txt')]
assert len(cases) == 116
for mode in ('fast', 'off', 'explicit'):
    print("loading", mode)
    lib = c.CDLL('/'+mode+'.so')
    assert local_step(lib)
    lib.position.argtypes = [c.c_double]*3
    lib.position.restype = c.c_double
    lib.alarm_bit.argtypes = [c.c_double]
    fused = mode == 'explicit' or (mode == 'fast' and os.uname().machine != 'x86_64')
    bits = []
    for a,b,offset,split_x,fused_x in cases:
        v = lib.position(a,b,offset)
        assert v == (fused_x if fused else split_x), (mode, v, split_x, fused_x)
        bits.append(str(deliver(lib, v)))
        if len(bits)==1:
            print(mode, v.hex(), bits[0])
    print('TRACE', mode, ''.join(bits))
    assert [deliver(lib, v) for v in (2.5, 2.5000000000000004, -2.5000000000000004, -2.5)] == [0,1,1,0]
rclpy.shutdown()
print('ROS_PASS')
