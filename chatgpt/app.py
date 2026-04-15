#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2024-01-30
##############################################
try:
    import uvicorn, os, sys
except ImportError as err:
    print("ImportError: %s" % (err))
    exit()

sys.path.insert(0, ".")
sys.path.insert(1, "/srv")


def daemon():
    pid = os.fork()
    if pid > 0:
        sys.exit(0)


if __name__ == "__main__":
    try:
        uvicorn.run(app="main:app", host="0.0.0.0", port=8080, log_level="info")
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
