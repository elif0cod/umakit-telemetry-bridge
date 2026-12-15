import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json

class TelemetrySubscriber(Node):
    def __init__(self):
        super().__init__('telemetry_subscriber')
        
        # /vehicle/telemetry topic'ini dinleyen subscriber[cite: 1]
        self.subscription = self.create_subscription(
            String,
            '/vehicle/telemetry',
            self.listener_callback,
            10
        )
        self.get_logger().info('Telemetry Subscriber başlatıldı, veriler dinleniyor...')

    def listener_callback(self, msg):
        try:
            data = json.loads(msg.data)
            self.get_logger().info(
                f"\n--- TELEMETRİ ALINDI ---\n"
                f"Hız: {data.get('speed')} km/h | Direksiyon: {data.get('steering')}°\n"
                f"Batarya: %{data.get('battery')} | Mod: {data.get('mode')}\n"
                f"Seq: {data.get('seq')} | Timestamp: {data.get('timestamp')}\n"
                f"-------------------------"
            )
        except json.JSONDecodeError:
            self.get_logger().error('Gelen veri JSON formatında değil!')

def main(args=None):
    rclpy.init(args=args)
    node = TelemetrySubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
