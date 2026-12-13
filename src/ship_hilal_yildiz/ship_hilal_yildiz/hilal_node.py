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

        # İki aşamalı hilal hareketi parametreleri
        self.outer_duration = 7.0    # 1. Aşama: Dış yay süresi (saniye)
        self.turn_duration = 2.5     # 2. Aşama: Uçta geri dönüş süresi (saniye)
        self.inner_duration = 5.5    # 3. Aşama: İç yay süresi (saniye)
        self.total_duration = self.outer_duration + self.turn_duration + self.inner_duration

        self.elapsed = 0.0
        self.finished = False

        self.timer = self.create_timer(0.1, self.step_callback)
        self.get_logger().info('HilalNode basladi. Iki asamali hilal rotasi ciziliyor...')

    def step_callback(self):
        if self.finished:
            return

        dt = 0.1
        self.elapsed += dt

        twist = Twist()

        if self.elapsed <= self.outer_duration:
            # 1. Aşama: Geniş dış yay
            twist.linear.x = 0.45
            twist.angular.z = 0.35
            rem_dist = (self.outer_duration - self.elapsed) * 0.45 + self.inner_duration * 0.35
        elif self.elapsed <= self.outer_duration + self.turn_duration:
            # 2. Aşama: Hilal ucunda içeri dönüş
            twist.linear.x = 0.05
            twist.angular.z = 1.05
            rem_dist = self.inner_duration * 0.35
        elif self.elapsed < self.total_duration:
            # 3. Aşama: Daha dar iç yay (ters yöne kıvrım)
            twist.linear.x = 0.35
            twist.angular.z = -0.45
            rem_dist = (self.total_duration - self.elapsed) * 0.35
        else:
            # Gemiyi durdur ve yildiz_node'u tetikle
            self.cmd_pub.publish(Twist())

            dist_msg = Float64()
            dist_msg.data = 0.0
            self.dist_pub.publish(dist_msg)

            done_msg = Bool()
            done_msg.data = True
            self.done_pub.publish(done_msg)

            self.finished = True
            self.get_logger().info('Hilal rotasi tamamlandi! Yildiz node tetiklendi.')
            self.timer.cancel()
            return

        dist_msg = Float64()
        dist_msg.data = float(max(0.0, rem_dist))
        self.dist_pub.publish(dist_msg)
        self.cmd_pub.publish(twist)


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
