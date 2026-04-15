#!/usr/bin/env python3
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-06-26
##############################################
import json
from gpsdclient import GPSDClient

# get your data as json strings:
# with GPSDClient(host="127.0.0.1") as client:
#     for result in client.json_stream():
#         print(result)

# or as python dicts (optionally convert time information to `datetime` objects)
# with GPSDClient() as client:
#     for result in client.dict_stream(convert_datetime=True, filter=["TPV"]):
#         # print("Latitude: %s" % result.get("lat", "n/a"))
#         # print("Longitude: %s" % result.get("lon", "n/a"))
#         lat = result.get("lat", 0.0)
#         lon = result.get("lon", 0.0)
#         alt = result.get("alt", 0.0)
#         climb = result.get("climb", 0.0)
#         speed = result.get("speed", 0.0)
#         data = {"lat": lat, "lon": lon, "alt": alt, "speed": speed, "climb": climb}
#         print(data)
#
# you can optionally filter by report class
# with GPSDClient() as client:
#    for result in client.dict_stream(filter=["TPV", "SKY"]):
#        print(result)


import random, requests, time
from datetime import datetime

while True:
    gps = {
        "lat": f"31.23{random.randint(0, 1000)}",
        "lon": f"121.47{random.randint(0, 1000)}",
        "alt": f"{random.randint(0, 1000)}",
        "speed": f"{random.randint(0, 100)}",
        "climb": -0.5,
    }
    id = "f50ba3449d814f6f81dca60c975d3813"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # params = {"id": "10000", "lat": gps["lat"], "lon": gps["lon"], "timestamp": timestamp, "hdop": "3", "altitude": gps["alt"], "speed": gps["speed"]}
    params = {"id": id, "lat": gps["lat"], "lon": gps["lon"], "timestamp": timestamp, "hdop": "3", "altitude": gps["alt"], "speed": gps["speed"]}

    response = requests.get("http://47.100.253.187:5055", params=params)
    print(response.status_code)
    time.sleep(5)
