tail -n 1000 /tmp/broadcast.log > /tmp/broadcast.log.tail
rm -rf /tmp/broadcast.log
pkill -f /srv/broadcast/app.py
python3 /srv/broadcast/app.py -d

tail -n 1000 /tmp/telpher.log > /tmp/telpher.log.tail
rm -rf /tmp/telpher.log
pkill -f /srv/broadcast/telpher.py
python3 /srv/broadcast/telpher.py -d
