#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Date: 2023-10-25
##############################################
try:
    import uvicorn, logging, sys
except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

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
        "console": {
            "()": "uvicorn.logging.DefaultFormatter",
            # "fmt": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            # "%(asctime)s - %(module)s - %(funcName)s - line:%(lineno)d - %(levelname)s - %(message)s"
            "fmt": "[%(asctime)s] %(levelname)-5s %(message)s - [%(module)s.%(name)s.%(funcName)s: %(lineno)d]",
            "use_colors": True,
        },
    },
    "handlers": {
        "console": {
            "formatter": "console",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
        # "default": {"formatter": "default", "class": "logging.handlers.TimedRotatingFileHandler", "filename": f"{LOGDIR}/uvicorn.log"},
        # "access": {"formatter": "access", "class": "logging.handlers.TimedRotatingFileHandler", "filename": f"{LOGDIR}/access.log"},
    },
    "loggers": {
        "": {"handlers": ["console"], "level": "DEBUG"},
        # "uvicorn.error": {"level": "INFO"},
        # "uvicorn.access": {"handlers": ["access"], "level": "INFO", "propagate": False},
    },
}

# def daemon():
#     pid = os.fork()
#     if pid > 0:
#         sys.exit(0)

if __name__ == "__main__":
    try:
        uvicorn.run(
            app="main:app", host="0.0.0.0", port=8080, log_level="info", reload=True
        )  # workers=1, limit_concurrency=2048  log_config=LOGGING_CONFIG
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
