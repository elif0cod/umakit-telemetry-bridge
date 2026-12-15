#!/usr/bin/env python3
"""
UMAKİT Otonom Ekibi - Elif Pakdemirli
Adım 2: ROS 2 -> MQTT Telemetri Köprüsü (telemetry_bridge)
Protokol: MQTT over WebSocket (WSS) - Port 443
Topic: umakit/telemetry/elif-pakdemirli
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import paho.mqtt.client as mqtt
import json
import time
import os
import ssl

class TelemetryBridgeNode(Node):
    def __init__(self):
        super().__init__('telemetry_bridge')
        self.get_logger().info('UMAKİT Telemetri Köprüsü Başlatılıyor...')

        # 1. Konfigürasyonu Harici Dosyadan Yükle (Hassas Bilgi İzolasyonu)
        config_path = os.path.join(os.path.dirname(__file__), 'config.json')
        config = {
            "broker_host": "lab.umakit.org",
            "broker_port": 443,
            "ws_path": "/mqtt",
            "username": "umakit_student",
            "password": "umakit_lab_2026!",
            "topic": "umakit/telemetry/elif-pakdemirli"
        }
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                config.update(json.load(f))

        self.mqtt_topic = "umakit/telemetry/elif-pakdemirli"

        # 2. MQTT over WebSocket (WSS) İstemcisi Başlatma
        try:
            self.mqtt_client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"ros2_elif-pakdemirli_{int(time.time())}",
                transport="websockets"
            )
        except AttributeError:
            self.mqtt_client = mqtt.Client(
                client_id=f"ros2_elif-pakdemirli_{int(time.time())}",
                transport="websockets"
            )

        self.mqtt_client.tls_set(cert_reqs=ssl.CERT_NONE)
        self.mqtt_client.ws_set_options(path=config.get("ws_path", "/mqtt"))
        self.mqtt_client.username_pw_set(config["username"], config["password"])

        try:
            self.mqtt_client.connect(config["broker_host"], config["broker_port"], 60)
            self.mqtt_client.loop_start()
            self.get_logger().info(f'✅ lab.umakit.org WSS Broker\'a bağlandı. Hedef: {self.mqtt_topic}')
        except Exception as e:
            self.get_logger().error(f'MQTT Bağlantı Hatası: {e}')

        # 3. Yerel ROS 2 Topic Aboneliği
        self.subscription = self.create_subscription(
            String,
            '/vehicle/telemetry',
            self.telemetry_callback,
            10
        )
        self.seq = 0

    def telemetry_callback(self, msg):
        try:
            # Gelen yerel mesajı ayrıştır
            local_data = json.loads(msg.data)
            self.seq += 1

            # Görev formatına ve lab.umakit.org paneline uygun JSON paketi
            telemetry_packet = {
                "speed": float(local_data.get("speed", 0.0)),         # 0 - 40 km/h
                "steering": float(local_data.get("steering", 0.0)),   # -30° ile +30°
                "battery": float(local_data.get("battery", 90.0)),    # %0 - 100
                "voltage": float(local_data.get("voltage", 33.2)),     # 0 - 33.8V
                "current": float(local_data.get("current", 12.0)),
                "throttle": float(local_data.get("throttle", 45.0)),
                "brake": float(local_data.get("brake", 0.0)),
                "mode": "AUTONOMOUS",
                "node": "elif-pakdemirli",
                "seq": self.seq,
                "timestamp": int(time.time())
            }

            payload = json.dumps(telemetry_packet)
            self.mqtt_client.publish(self.mqtt_topic, payload, qos=0)
            self.get_logger().info(f'[{self.seq}] Telemetri Aktarıldı -> Hız: {telemetry_packet["speed"]} km/h, Direksiyon: {telemetry_packet["steering"]}°')
        except Exception as e:
            self.get_logger().error(f'Telemetri aktarım hatası: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = TelemetryBridgeNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.mqtt_client.loop_stop()
        node.mqtt_client.disconnect()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

