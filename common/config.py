#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-07-02
##############################################
try:
    import os, sys, logging
    from configparser import ConfigParser, NoSectionError
except ImportError as err:
    print("ImportError: %s" % (err))


class ConfigFile:
    def __init__(self, cfgfile, logfile=None) -> None:
        if logfile:
            logging.basicConfig(level=logging.NOTSET, format="%(asctime)s %(levelname)-8s %(message)s", datefmt="%Y-%m-%d %H:%M:%S", filename=logfile, filemode="a")
        else:
            logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-8s %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
        self.conf = ConfigParser()
        if os.path.exists(cfgfile):
            self.conf.read(cfgfile)
            logging.info("load config from: %s" % cfgfile)
            logging.info("Config: %s" % self.show())
        else:
            error = f"config file isn't exist: {cfgfile}"
            logging.error(error)
            raise Exception(error)

    def default(self, key=None):
        if key and key in self.conf.defaults():
            return dict(self.conf.defaults())[key]
        else:
            return self.conf.defaults()

    def section(self):
        print(self.conf.sections())

    def config(self, section):
        if section and self.conf.has_section(section):
            return dict(self.conf.items(section))
        else:
            return None

    def option(self, section, key):
        if self.conf.has_option(section, key):
            # print("%s : %s" % (section, self.conf.get(section, key)))
            return self.conf.get(section, key)
        return None

    def show(self):
        conf = {}
        for item in self.conf.sections():
            conf[item] = dict(self.conf.items(item))

        return conf


# conf = ConfigFile("config/development.ini")
# conf.default()
# print("-" * 50)
# conf.section()
# print("-" * 50)
# conf.config("telpher")
# print("-" * 50)
# print(conf.option("mqtt", "username"))
# print(conf.option("mqtt", "ttt"))
# print("-" * 50)
# conf.show()
