
pip3 install -i <https://pypi.doubanio.com/simple> paho-mqtt

docker exec -it addon_core_mosquitto bash

mosquitto_sub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ile -t /test
mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ile -t /test -m hello

mosquitto_sub -h 47.100.253.187 -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /test
mosquitto_pub -h 47.100.253.187 -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /test -m hello

mosquitto_pub -h 47.100.253.187 -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/message -m hello
