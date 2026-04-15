#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-10-28
##############################################
try:
    import random, time, os, sys, re, requests, dbm
    import logging, logging.handlers

    # from geopy.distance import distance
    from paho.mqtt import client as mqtt, publish
    from datetime import datetime
    from urllib.parse import urlencode
    from optparse import OptionParser, OptionGroup

    from education.module.baidu import Baidu
    from education.module.smartsuperv import SmartSuperV
except ImportError as err:
    print("ImportError: %s" % (err))


class Album:
    def __init__(self) -> None:
        usage = "usage: %prog [options] start|stop|restart"
        self.parser = OptionParser(usage)
        self.parser.add_option(
            "-c",
            "--config",
            dest="config",
            help="config file",
            default="/srv/config.ini",
            metavar="/srv/config.ini",
        )
        self.parser.add_option(
            "-l",
            "--logfile",
            dest="logfile",
            help="log file",
            default=None,
            metavar="/tmp/" + os.path.basename(__file__).replace(".py", ".log"),
        )
        self.parser.add_option("", "--debug", action="store_true", dest="debug", help="debug mode")
        self.parser.add_option("-d", "--daemon", dest="daemon", action="store_true", help="run as daemon")
        (self.options, self.args) = self.parser.parse_args()
        super().__init__(cfgfile=self.options.config, logfile=self.options.logfile)

        self.cache = dbm.open(file="/var/tmp/cache.dbm", flag="c")

        if self.options.logfile:
            logging.basicConfig(level=logging.NOTSET, format="%(asctime)s %(levelname)-8s %(message)s", datefmt="%Y-%m-%d %H:%M:%S", filename=self.options.logfile, filemode="a")
        else:
            logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-8s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
        self.logging = logging.getLogger()

        self.host = os.getenv("MQTT_HOSTNAME", "127.0.0.1")
        self.username = os.getenv("MQTT_USERNAME", "homeassistant")
        self.password = os.getenv("MQTT_PASSWORD", "fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8")
        self.port = int(os.getenv("MQTT_PORT", "1883"))
        self.client_id = f"album-{random.randint(0, 1000)}"

        self.client = mqtt.Client(self.client_id, protocol=mqtt.MQTTv5)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        self.client.username_pw_set(self.username, self.password)

    def on_connect(self, client, userdata, flags, reasonCode, properties=None) -> None:
        if reasonCode == 0:
            self.logging.info("MQTT 链接成功")
            time.sleep(1)
            client.subscribe("/album/ask", qos=0, options=None, properties=None)

        else:
            self.logging.error(f"MQTT 链接失败，状态吗: {reasonCode}")

    def on_message(self, client, userdata, msg) -> None:
        self.logging.info(f"Topic: {msg.topic}, Message:  {msg.payload.decode()}")

        try:
            sentence = msg.payload.decode()
            if msg.topic == "/album/ask":
                baidu = Baidu()
                baidu.picture(sentence)
                # client.publish("/xiaomi/message", "播报系统准备就绪", qos=2)
            elif msg.topic == "/xiaomi/search":
                response = requests.get(url=self.chatgpt, params={"question": question})
                if response.status_code == 200:
                    gpt = response.json()
                    answer = gpt["answer"]

                    if answer:
                        self.cache[question] = answer
                        self.logging.info("Chatgpt: %s" % gpt)
            if answer:
                result = client.publish(topic=topic, payload=answer, qos=2)
                status = result[0]
                if status == 0:
                    self.logging.info(f"Send {question} to topic {topic}")
                else:
                    self.logging.warn(f"Failed to send message to topic {topic}")
        except Exception as e:
            self.logging.error("Exception on_message: %s" % e)
            # sys.exit(1)
        self.logging.debug("-" * 50)

    def on_disconnect(self, client, userdata, reasonCode, properties=None):
        self.logging.info("Unexpected disconnection reasonCode = " + str(reasonCode))
        try:
            if reasonCode != 0:
                client.reconnect()
                self.logging.info("Unexpected MQTT disconnection. Attempting to reconnect.")

        except Exception as e:
            self.logging.error("Exception on_disconnect %s" % err)
            sys.exit(1)

    def daemon(self):
        pid = os.fork()
        if pid > 0:
            sys.exit(0)

    def run(self):
        if self.options.debug:
            print("=" * 50)
            print(self.options, self.args)
            print("=" * 50)

        if self.options.daemon:
            self.daemon()

        try:
            self.client.connect(self.host, self.port)
            # self.client.loop_start()
            self.client.loop_forever()
        except Exception as err:
            self.logging.error("Exception Run %s" % err)


if __name__ == "__main__":
    try:
        broadcast = Broadcast()
        broadcast.run()
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
