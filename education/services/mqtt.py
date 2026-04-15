from paho.mqtt import client, publish
import logging
import random
import os

from config import MQTT_HOSTNAME, MQTT_USERNAME, MQTT_PASSWORD, MQTT_PORT


class Mqtt:
    def __init__(self) -> None:
        self.log = logging.getLogger(__class__.__name__)
        self.hostname = MQTT_HOSTNAME
        self.username = MQTT_USERNAME
        self.password = MQTT_PASSWORD
        self.port = MQTT_PORT
        self.client_id = f"album-{random.randint(0, 1000)}"
        self.auth = {"username": self.username, "password": self.password}

    def publish(self, topic, message):
        try:
            publish.single(topic, payload=message, qos=2, retain=False, hostname=self.hostname, port=self.port, client_id=self.client_id, keepalive=60, will=None, auth=self.auth, tls=None, protocol=client.MQTTv5, transport="tcp")
            self.log.info(f"MQTT topic: {topic}, msg: {message.encode()}")
        except Exception as err:
            self.log.error(f"MQTT {err}")

    def clean(self, topic):
        try:
            publish.single(topic, payload="", qos=2, retain=True, hostname=self.hostname, port=self.port, client_id=self.client_id, keepalive=60, will=None, auth=self.auth, tls=None, protocol=client.MQTTv5, transport="tcp")
            self.log.debug(f"MQTT topic: {topic}")
        except Exception as err:
            self.log.error(f"MQTT {err}")
