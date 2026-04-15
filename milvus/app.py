#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-07-07
##############################################
try:
    import uvicorn, logging, sys

    from config import LOGDIR
except ImportError as err:
    print("ImportError: %s" % (err))
    exit()

#
# try:

# except Exception as e:

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "()": "uvicorn.logging.DefaultFormatter",
            "fmt": "[%(asctime)s] %(levelname)-5s %(message)s - [%(module)s.%(name)s.%(funcName)s: %(lineno)d]",
            "use_colors": None,
        },
        "access": {
            "()": "uvicorn.logging.AccessFormatter",
            "fmt": '%(levelprefix)s %(client_addr)s - "%(request_line)s" %(status_code)s',
        },
    },
    "handlers": {
        "default": {"formatter": "default", "class": "logging.handlers.TimedRotatingFileHandler", "filename": f"{LOGDIR}/uvicorn.log"},
        "access": {"formatter": "access", "class": "logging.handlers.TimedRotatingFileHandler", "filename": f"{LOGDIR}/access.log"},
    },
    "loggers": {
        "": {"handlers": ["default"], "level": "INFO"},
        "uvicorn.error": {"level": "INFO"},
        "uvicorn.access": {"handlers": ["access"], "level": "INFO", "propagate": False},
    },
}


# def daemon():
#     pid = os.fork()
#     if pid > 0:
#         sys.exit(0)

if __name__ == "__main__":
    try:
        # if LOGFILE:
        #     logging.basicConfig(level=logging.NOTSET, format="%(asctime)s %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s", datefmt="%Y-%m-%d %H:%M:%S", filename=LOGFILE, filemode="a")
        # else:
        #     logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

        # logging.addHandler(logging.StreamHandler())

        uvicorn.run(app="main:app", host="0.0.0.0", port=8000, workers=1, limit_concurrency=2048, log_config=LOGGING_CONFIG)
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
