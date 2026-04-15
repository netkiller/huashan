#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-06-26
##############################################
try:
    import random, time, os, sys, re, requests, dbm
    import logging, logging.handlers

    # from geopy.distance import distance
    from paho.mqtt import client as mqtt, publish
    from gpsdclient import GPSDClient
    from datetime import datetime
    from urllib.parse import urlencode
    from optparse import OptionParser, OptionGroup

    module = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/common"
    sys.path.insert(0, ".")
    sys.path.insert(0, module)
    from config import ConfigFile
except ImportError as err:
    print("ImportError: %s" % (err))


class Broadcast(ConfigFile):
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

        self.remotehost = self.option("mqtt", "remote.host")
        self.host = self.option("mqtt", "local.host")
        self.username = self.option("mqtt", "username")
        self.password = self.option("mqtt", "password")
        self.port = 1883
        self.client_id = f"broadcasts-{random.randint(0, 1000)}"

        self.client = mqtt.Client(self.client_id, protocol=mqtt.MQTTv5)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        self.client.username_pw_set(self.username, self.password)

        self.stopword = self.option("broadcast", "stopword")
        self.chatgpt = self.option("broadcast", "chatgpt")

    def on_connect(self, client, userdata, flags, reasonCode, properties=None) -> None:
        if reasonCode == 0:
            self.logging.info("Connected to MQTT host!")
            client.subscribe("/xiaomi/ask", qos=2, options=None, properties=None)
            client.subscribe("/xiaomi/search", qos=2, options=None, properties=None)
            time.sleep(1)
            client.publish("/xiaomi/message", "播报系统准备就绪", qos=2)
        else:
            self.logging.error(f"Failed to connect, return code {reasonCode}")

    def on_message(self, client, userdata, msg) -> None:
        self.logging.info(f"Topic: {msg.topic}, Message:  {msg.payload.decode()}")
        question = msg.payload.decode()
        answer = None
        topic = "/xiaomi/message"
        try:
            if msg.topic == "/xiaomi/ask":
                if not os.path.exists(self.stopword):
                    self.logging.info("create file: %s" % self.stopword)
                    with open(self.stopword, "w") as file:
                        file.write("小爱|小度")
                with open(self.stopword, "r") as file:
                    keyword = file.read() + "|小爱|小度"
                    # pattern = re.compile("|".join(keyword))
                    pattern = re.compile(keyword)
                    result = pattern.findall(question)
                    self.logging.info(f"Stopword pattern: {result}")
                    if result:
                        self.logging.info("Stop word: %s" % keyword)
                        return
                if question.encode() in self.cache.keys():
                    answer = self.cache[question]
                    self.logging.info(f"DBM cache, Question: {question}, Answer: {answer.decode()}")
                else:
                    client.publish(topic="/xiaomi/search", payload=question, qos=2)
                    self.logging.info(f"Send {question} to topic /xiaomi/search")
                    return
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
