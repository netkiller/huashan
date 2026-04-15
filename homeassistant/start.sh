tail -n 1000 /tmp/device.log > /tmp/device.log.tail
rm -rf /tmp/device.log
pkill -f /srv/homeassistant/device.py
python3 /srv/homeassistant/device.py -d