import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Bool, Float64
from std_srvs.srv import Trigger


class YildizNode(Node):
    def __init__(self):
        super().__init__('yildiz_node')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.dist_pub = self.create_publisher(Float64, '/remaining_distance', 10)

        self.hilal_sub = self.create_subscription(
            Bool, '/hilal_completed', self.hilal_callback, 10
        )

        # Her kosede durduktan sonra RQT uzerinden tetiklenecek servis
        self.srv = self.create_service(
            Trigger, '/next_star_corner', self.next_corner_callback
        )

        # 5 koseli yildiz parametreleri (144 derece = 4*pi/5 rad dis donus acisi)
        self.total_edges = 5
        self.current_edge = 0
        self.edge_length = 2.0        # metre
        self.linear_speed = 0.5       # m/s
        self.angular_speed = 0.6      # rad/s
        self.turn_angle = 4.0 * math.pi / 5.0  # 144 derece

        self.edge_duration = self.edge_length / self.linear_speed
        self.turn_duration = self.turn_angle / self.angular_speed

        # Durum makinesi: WAIT_HILAL -> MOVE_EDGE -> WAIT_SERVICE -> TURN_CORNER -> DONE
        self.state = 'WAIT_HILAL'
        self.phase_elapsed = 0.0

        self.timer = self.create_timer(0.1, self.step_callback)
        self.get_logger().info('YildizNode hazir. HilalNode bitis sinyali bekleniyor...')

    def hilal_callback(self, msg):
        if msg.data and self.state == 'WAIT_HILAL':
            self.get_logger().info('Hilal sinyali alindi! Yildiz cizimi basliyor (Kenar 1/5).')
            self.state = 'MOVE_EDGE'
            self.phase_elapsed = 0.0

    def next_corner_callback(self, request, response):
        if self.state == 'WAIT_SERVICE':
            self.get_logger().info(
                f'Servis tetiklendi! Kose {self.current_edge} donuluyor ve sonraki kenara geciliyor.'
            )
            self.state = 'TURN_CORNER'
            self.phase_elapsed = 0.0
            response.success = True
            response.message = f'Kose {self.current_edge} icin devam ediliyor.'
        else:
            response.success = False
            response.message = f'Su an servis beklenmiyor (Mevcut durum: {self.state}).'
        return response

    def publish_remaining_distance(self, current_edge_rem):
        rem_edges = max(0, self.total_edges - self.current_edge - 1)
        total_rem = current_edge_rem + (rem_edges * self.edge_length)
        msg = Float64()
        msg.data = float(max(0.0, total_rem))
        self.dist_pub.publish(msg)

    def step_callback(self):
        dt = 0.1

        if self.state in ('WAIT_HILAL', 'DONE'):
            return

        if self.state == 'MOVE_EDGE':
            self.phase_elapsed += dt
            rem_in_edge = max(0.0, self.edge_length - (self.phase_elapsed * self.linear_speed))
            self.publish_remaining_distance(rem_in_edge)

            if self.phase_elapsed < self.edge_duration:
                twist = Twist()
                twist.linear.x = self.linear_speed
                self.cmd_pub.publish(twist)
            else:
                self.cmd_pub.publish(Twist())
                self.current_edge += 1
                if self.current_edge >= self.total_edges:
                    self.publish_remaining_distance(0.0)
                    self.state = 'DONE'
                    self.get_logger().info('Yildiz rotasi tamamen tamamlandi!')
                    self.timer.cancel()
                else:
                    self.state = 'WAIT_SERVICE'
                    self.get_logger().info(
                        f'Kose {self.current_edge}/5 noktasina gelindi ve duruldu. '
                        'Devam etmek icin RQT uzerinden /next_star_corner servisini cagirin!'
                    )

        elif self.state == 'WAIT_SERVICE':
            self.cmd_pub.publish(Twist())
            self.publish_remaining_distance(0.0)

        elif self.state == 'TURN_CORNER':
            self.phase_elapsed += dt
            self.publish_remaining_distance(0.0)

            if self.phase_elapsed < self.turn_duration:
                twist = Twist()
                twist.angular.z = self.angular_speed
                self.cmd_pub.publish(twist)
            else:
                self.cmd_pub.publish(Twist())
                self.state = 'MOVE_EDGE'
                self.phase_elapsed = 0.0
                self.get_logger().info(f'Kenar {self.current_edge + 1}/5 ciziliyor...')


def main(args=None):
    rclpy.init(args=args)
    node = YildizNode()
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
