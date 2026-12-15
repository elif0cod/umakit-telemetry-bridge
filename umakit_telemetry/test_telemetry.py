#!/usr/bin/env python3
"""
UMAKİT Otonom Ekibi - Elif Pakdemirli
lab.umakit.org Canlı Test Scripti (MQTT over WebSocket - Port 443)
Gereksinim: pip install paho-mqtt
"""

import paho.mqtt.client as mqtt
import json
import time
import math
import ssl

# Cloudflare arkasından güvenli port 443 (WSS) ile bağlanıyoruz
BROKER = "lab.umakit.org"
PORT = 443
WS_PATH = "/mqtt"
TOPIC = "umakit/telemetry/elif-pakdemirli"
USER = "umakit_student"
PASS = "umakit_lab_2026!"

# paho-mqtt v1 ve v2 uyumlu Client tanımı
try:
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, 
        client_id="test_elif-pakdemirli_" + str(int(time.time())),
        transport="websockets"
    )
except AttributeError:
    client = mqtt.Client(
        client_id="test_elif-pakdemirli_" + str(int(time.time())),
        transport="websockets"
    )

client.tls_set(cert_reqs=ssl.CERT_NONE)
client.ws_set_options(path=WS_PATH)
client.username_pw_set(USER, PASS)

print(f"Bağlantı kuruluyor: wss://{BROKER}:{PORT}{WS_PATH} ...")
client.connect(BROKER, PORT, 60)
client.loop_start()
print(f"✅ lab.umakit.org Broker'a Başarıyla Bağlandı! Topic: {TOPIC}")

step = 0
try:
    while True:
        step += 1
        t = step * 0.1
        # Hız 0 - 40 km/h, Direksiyon -30°..+30°
        data = {
            "speed": round(max(0.0, min(40.0, 20.0 + 15.0 * math.sin(t * 0.4))), 1),
            "steering": round(max(-30.0, min(30.0, 20.0 * math.sin(t * 0.3))), 1),
            "battery": round(max(10.0, 92.0 - (step * 0.02)), 0),
            "voltage": 33.2,
            "current": 14.8,
            "throttle": 52,
            "brake": 0,
            "mode": "AUTONOMOUS",
            "node": "elif-pakdemirli",
            "seq": step,
            "timestamp": int(time.time())
        }
        client.publish(TOPIC, json.dumps(data))
        print(f"[{step}] Gönderildi -> Hız: {data['speed']} km/h, Direksiyon: {data['steering']}°")
        time.sleep(0.1) # 10 Hz Telemetri Akışı
except KeyboardInterrupt:
    print("\nDurduruldu.")
    client.loop_stop()
    client.disconnect()

