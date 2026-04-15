#!/bin/bash

# docker build --tag netkiller/education:latest .
# docker stop education
# docker rm education
# docker run --name education --restart=unless-stopped -d --network host \
# -e REDIS_HOST=dev.aigcsst.cn \
# -e REDIS_PASSWORD=0E8AAA08 \
# -e MQTT_HOSTNAME=dev.aigcsst.cn \
# -e MQTT_USERNAME=homeassistant \
# -e MQTT_PASSWORD=fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 \
# netkiller/education:latest

# docker logs -f education

git pull
docker rmi -f education
python docker.py -e development up education
python docker.py -e development logs -f education