import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool, Float64


class HilalNode(Node):
    def __init__(self):
        super().__init__('hilal_node')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.done_pub = self.create_publisher(Bool, '/hilal_completed', 10)
        self.dist_pub = self.create_publisher(Float64, '/remaining_distance', 10)

        # Hilal yay hareketi parametreleri
        self.linear_speed = 0.4      # m/s
        self.angular_speed = 0.35    # rad/s
        self.total_duration = 8.0    # saniye
        self.elapsed = 0.0
        self.finished = False

        self.timer = self.create_timer(0.1, self.step_callback)
        self.get_logger().info('HilalNode basladi. Hilal rotasi ciziliyor...')

    def step_callback(self):
        if self.finished:
            return

        dt = 0.1
        self.elapsed += dt

        remaining_time = max(0.0, self.total_duration - self.elapsed)
        remaining_dist = remaining_time * self.linear_speed

        dist_msg = Float64()
        dist_msg.data = float(remaining_dist)
        self.dist_pub.publish(dist_msg)

        twist = Twist()
        if self.elapsed < self.total_duration:
            twist.linear.x = self.linear_speed
            twist.angular.z = self.angular_speed
            self.cmd_pub.publish(twist)
        else:
            # Gemiyi durdur
            self.cmd_pub.publish(Twist())

            # Kalan mesafeyi 0.0 olarak yayinla
            zero_msg = Float64()
            zero_msg.data = 0.0
            self.dist_pub.publish(zero_msg)

            # Yildiz node'una gecis sinyali gonder
            done_msg = Bool()
            done_msg.data = True
            self.done_pub.publish(done_msg)

            self.finished = True
            self.get_logger().info('Hilal rotasi tamamlandi! Yildiz node tetiklendi.')
            self.timer.cancel()


def main(args=None):
    rclpy.init(args=args)
    node = HilalNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
