#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-06-26
##############################################
try:
    import random, time, os, sys, re, requests
    import logging, logging.handlers
    from geopy.distance import distance
    from paho.mqtt import publish, client
    from gpsdclient import GPSDClient
    from datetime import datetime
    from urllib.parse import urlencode
    from optparse import OptionParser, OptionGroup

except ImportError as err:
    print("ImportError: %s" % (err))


class Traccar:
    host = ""

    def __init__(self, debug=False) -> None:
        usage = "usage: %prog [options] identifier"
        self.parser = OptionParser(usage)
        self.parser.add_option("", "--host", dest="host", help="记录日志文件", default=None, metavar="https://host:5055")
        self.parser.add_option("-m", "--machine-id", action="store_true", dest="machine", help="使用 Linux 机器ID作为设备ID")
        self.parser.add_option(
            "-l",
            "--logfile",
            dest="logfile",
            help="记录日志文件",
            default=None,
            metavar="/tmp/" + os.path.basename(__file__).replace(".py", ".log"),
        )
        self.parser.add_option("-t", "--test", action="store_true", dest="test", help="数据推送测试")
        self.parser.add_option("-d", "--daemon", dest="daemon", action="store_true", help="后台运行")
        self.parser.add_option("", "--debug", action="store_true", dest="debug", help="调试模式")

        (self.options, self.args) = self.parser.parse_args()

        if self.options.logfile:
            logging.basicConfig(level=logging.NOTSET, format="%(asctime)s %(levelname)-6s %(message)s", datefmt="%Y-%m-%d %H:%M:%S", filename=self.options.logfile, filemode="a")
        else:
            logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-6s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
        self.logging = logging.getLogger()

    def machineId(self):
        id = ""
        try:
            with open("/etc/machine-id", "r") as file:
                id = file.read()
        except Exception as err:
            self.logging.error(err)
        return id

    def osmand(self, gps):
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            params = {"id": self.id, "lat": gps["lat"], "lon": gps["lon"], "timestamp": timestamp, "hdop": "3", "altitude": gps["alt"], "speed": gps["speed"]}
            response = requests.get(self.host, params=params)
            self.logging.info(f"Traccar osmand: {response.status_code}, {response.reason}")
        except Exception as err:
            self.logging.error(err)

    def test(self):
        data = {
            "lat": f"31.23{random.randint(0, 1000)}",
            "lon": f"121.47{random.randint(0, 1000)}",
            "alt": f"{random.randint(0, 1000)}",
            "speed": f"{random.randint(0, 100)}",
            "climb": -0.5,
        }
        self.osmand(data)

    def daemon(self):
        pid = os.fork()
        if pid > 0:
            sys.exit(0)

    def run(self):
        try:
            with GPSDClient() as client:
                for result in client.dict_stream(convert_datetime=True, filter=["TPV"]):
                    lat = result.get("lat", 0.0)
                    lon = result.get("lon", 0.0)
                    alt = result.get("alt", 0.0)
                    climb = result.get("climb", 0.0)
                    speed = result.get("speed", 0.0)

                    data = {
                        "lat": lat,
                        "lon": lon,
                        "alt": alt,
                        "speed": speed,
                        "climb": climb,
                    }
                    if lat == 0.0 or lon == 0.0:
                        time.sleep(1)
                        continue
                    self.logging.info(data)
                    self.osmand(data)
                    time.sleep(1)

        except Exception as err:
            self.logging.error("GPSDClient %s" % err)

    def help(self):
        self.parser.print_help()
        exit()

    def main(self):
        if self.options.debug:
            print("=" * 50)
            print(self.options, self.args)
            print("=" * 50)

        if self.options.daemon:
            self.daemon()

        if self.options.host:
            self.host = self.options.host
        else:
            self.host = "http://47.100.253.187:5055"
            # self.help()

        if self.options.machine:
            self.id = self.machineId()
            self.run()
            exit()

        if not self.args:
            self.help()
        else:
            self.id = self.args[0]

        if self.options.test:
            self.test()
            exit()

        self.run()


if __name__ == "__main__":
    try:
        traccar = Traccar()
        traccar.main()

    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
