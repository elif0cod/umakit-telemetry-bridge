#!/usr/bin/env python3
"""
UMAKİT Otonom Ekibi - Elif Pakdemirli
Adım 1: Yerel Telemetri Simülasyon Düğümü (telemetry_publisher)
Topic: /vehicle/telemetry (5 Hz)
Hız: 0-40 km/h | Direksiyon: -30° ile +30°
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json
import math
import time

class TelemetryPublisherNode(Node):
    def __init__(self):
        super().__init__('telemetry_publisher')
        self.publisher_ = self.create_publisher(String, '/vehicle/telemetry', 10)
        
        # 5 Hz frekans (200 ms periyot)
        self.timer = self.create_timer(0.2, self.publish_telemetry)
        self.step = 0
        self.get_logger().info('telemetry_publisher düğümü 5 Hz ile başlatıldı...')

    def publish_telemetry(self):
        self.step += 1
        t = self.step * 0.2

        # 0 - 40 km/h hız ve -30°..+30° direksiyon salınımı
        speed = round(max(0.0, min(40.0, 18.0 + 14.0 * math.sin(t * 0.4))), 1)
        steering = round(max(-30.0, min(30.0, 22.0 * math.sin(t * 0.25))), 1)
        battery = round(max(15.0, 95.0 - (self.step * 0.01)), 0)

        data = {
            "speed": speed,
            "steering": steering,
            "battery": battery,
            "voltage": round(max(0.0, min(33.8, 33.2 + math.sin(t * 0.2) * 0.4)), 1),
            "current": round(14.0 + math.sin(t * 0.4) * 5.0, 1),
            "throttle": round(max(0, 40.0 + 30.0 * math.sin(t * 0.4)), 0),
            "brake": 0.0,
            "timestamp": int(time.time())
        }

        msg = String()
        msg.data = json.dumps(data)
        self.publisher_.publish(msg)
        self.get_logger().info(f'Yayınlandı [/vehicle/telemetry]: Hız={speed} km/h, Direksiyon={steering}°')

def main(args=None):
    rclpy.init(args=args)
    node = TelemetryPublisherNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

