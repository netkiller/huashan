#! /usr/bin/env python3
# -*- coding: UTF-8 -*-
##############################################
# Home	: http://netkiller.github.io
# Author: Neo <netkiller@msn.com>
##############################################
try:
    import os, sys, random, json, platform, subprocess, shelve
    import logging, logging.handlers
    import requests
    import paho.mqtt.client as mqtt
    from paho.mqtt import publish
    from optparse import OptionParser, OptionGroup

    module = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/common"
    sys.path.insert(0, ".")
    sys.path.insert(0, module)
    from config import ConfigFile
except ImportError as err:
    print("Error: %s" % (err))


class Homeassistant(ConfigFile):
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
            metavar="/var/log/" + os.path.basename(__file__).replace(".py", ".log"),
        )
        # self.parser.add_option("-t", "--test", action="store_true", dest="test", help="voice test")
        # self.parser.add_option("-s", "--save", dest="save", help="save as wav file")
        self.parser.add_option("", "--debug", action="store_true", dest="debug", help="debug mode")
        self.parser.add_option("-d", "--daemon", dest="daemon", action="store_true", help="run as daemon")

        (self.options, self.args) = self.parser.parse_args()

        super().__init__(cfgfile=self.options.config, logfile=self.options.logfile)

        if self.options.logfile:
            logging.basicConfig(level=logging.NOTSET, format="%(asctime)s %(levelname)-8s %(message)s", datefmt="%Y-%m-%d %H:%M:%S", filename=self.options.logfile, filemode="a")
        else:
            logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-6s %(message)s - %(filename)s_[line:%(lineno)d]", datefmt="%Y-%m-%d %H:%M:%S")

        self.logging = logging.getLogger(__name__)

        self.name = self.default("name")
        self.username = self.option("mqtt", "username")
        self.password = self.option("mqtt", "password")
        self.localhost = self.option("mqtt", "local.host")
        self.remotehost = self.option("mqtt", "remote.host")
        self.stopword = self.option("broadcast", "stopword")

        self.remote = mqtt.Client(client_id=f"homeassistant-{random.randint(0, 10000)}", protocol=mqtt.MQTTv5)
        self.remote.username_pw_set(self.username, self.password)
        self.remote.on_connect = self.on_connect
        self.remote.on_message = self.on_message
        self.remote.on_disconnect = self.on_disconnect
        self.remote.on_subscribe = self.on_subscribe
        self.remote.enable_logger(self.logging)

    def on_connect(self, client, userdata, flags, reasonCode, properties=None):
        self.logging.info("Remote connected with result code: " + str(reasonCode))

        client.subscribe("system/#", qos=2, options=None, properties=None)
        client.unsubscribe("system/output/+")
        # client.message_callback_add("system/+/restart", self.restart)

    def on_message(self, client, userdata, msg):
        self.logging.info(f"Topic: {msg.topic}, Message:  {msg.payload.decode()}")
        if msg.topic == "system/box/upgrade":
            command = "/usr/bin/git restore *"
            screen = self.command(command, cwd="/srv/huashan")
            self.logging.debug(f"Restore: {command}, Output: {screen}")
            command = "/usr/bin/git pull"
            screen = subprocess.check_output(command, cwd="/srv/huashan", shell=True)
            self.logging.info(f"Upgrade: {command}, Box: {self.machineId()}, Output: {screen.decode()}")
        elif msg.topic == "system/command":
            with open("/etc/machine-id", "r") as file:
                id = file.read().strip()
                screen = self.command(msg.payload.decode())
                self.logging.debug(f"{id}\n{screen}")
                client.publish(f"system/output/{id}", screen, 2)
        else:
            service = msg.topic.split("/")[1]

            command = f"systemctl restart {service}"
            screen = subprocess.check_output(command, cwd="/srv/huashan", shell=True)
            self.logging.info(f"Restart: {command}, Box: {self.machineId()}, Output: {screen.decode()}")

    def on_subscribe(self, client, userdata, mid, granted_qos, properties=None):
        self.logging.info(f"mid: {mid}, granted_qos:  {granted_qos}")

    def on_disconnect(self, client, userdata, reasonCode, properties=None):
        self.logging.info("Unexpected disconnection reasonCode = " + str(reasonCode))
        try:
            if reasonCode != 0:
                client.reconnect()
                self.logging.info("Unexpected MQTT disconnection. Attempting to reconnect.")
        except Exception as e:
            self.logging.error(e)
            sys.exit(1)

    def command(self, cmd, cwd="/root"):
        screen = subprocess.check_output(cmd, cwd=cwd, shell=True)
        return screen

    def debug(self, client, userdata, message):
        print("debug", message.payload)

    def machineId(self):
        id = ""
        if platform.system() == "Linux":
            with open("/etc/machine-id", "r") as file:
                id = file.read()
        else:
            id = platform.system()
        return id

    def getLanIpAddress(self):
        # try:
        #     hostname = socket.gethostname()
        #     ip_address = socket.gethostbyname(hostname)
        # except socket.gaierror as err:
        #     self.logging.error("Local ip address %s" % err)
        #     ip_address = "127.0.0.1"

        command = "/usr/bin/ip addr show eth0 | grep 'inet ' | awk '{print $2}' | cut -d/ -f1"
        screen = subprocess.check_output(command, shell=True)
        ip_address = screen.decode().replace("\n", "")

        return ip_address

    def getWanIpAddress(self):
        return requests.get("http://ifconfig.me/ip", timeout=1).text.strip()

    def machineId(self):
        id = ""
        with open("/etc/machine-id", "r") as file:
            id = file.read()
        device = {"name": self.name, "machineId": id, "lan": self.getLanIpAddress(), "wan": self.getWanIpAddress()}
        return json.dumps(device)

    def run(self):
        try:
            self.remote.connect(self.remotehost, 1883, 60)
            self.remote.loop_forever()
            # self.remote.loop_start()
        except Exception as err:
            self.logging.error("Remote connect %s" % err)

    def usage(self):
        self.parser.print_help()
        print("\nHomepage: https://www.netkiller.cn\tAuthor: Neo <netkiller@msn.com>")
        exit()

    def main(self):
        if self.options.debug:
            print("=" * 50)
            print(self.options, self.args)
            print("=" * 50)

        if self.options.daemon:
            pid = os.fork()
            if pid > 0:
                sys.exit(0)

        self.run()


if __name__ == "__main__":
    try:
        ha = Homeassistant()
        ha.main()

    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
