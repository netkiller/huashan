resize2fs /dev/mmcblk2p4

cat << EOF > /etc/sysctl.d/ipv6.conf
net.ipv6.conf.all.disable_ipv6 = 1
net.ipv6.conf.default.disable_ipv6 = 1
net.ipv6.conf.lo.disable_ipv6 = 1
net.ipv6.conf.eth0.disable_ipv6 = 1
EOF

docker update homeassistant --restart=always
docker update addon_core_mosquitto --restart=always

docker exec -it homeassistant bash
wget -O - https://get.hacs.xyz | bash -

apt install -y pip gpsd 
pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

scp .ssh/id_rsa root@homeassistant.local:/root/.ssh/

apt install git uuid -y
uuid > /etc/machine-id
chmod 600 ~/.ssh/id_rsa

git config pull.rebase true
git clone git@gitee.com:netkiller/huashan.git /srv/huashan/

mkdir -p /var/log/huashan/
cp /srv/huashan/broadcast/*.service /etc/systemd/system/
cp /srv/huashan/cloud/*.service /etc/systemd/system/
cp /srv/huashan/homeassistant/*.service /etc/systemd/system/

cat << EOF > /etc/default/homeassistant
CFGFILE=/srv/huashan/config/development.ini
LOGFILE=/var/log/huashan/homeassistant.log
EOF

cat << EOF > /etc/default/cloud
CFGFILE=/srv/huashan/config/development.ini
LOGFILE=/var/log/huashan/cloud.log
EOF

cat << EOF > /etc/default/broadcast
CFGFILE=/srv/huashan/config/development.ini
LOGFILE=/var/log/huashan/broadcast.log
EOF

cat << EOF > /etc/default/telpher
CFGFILE=/srv/huashan/config/development.ini
LOGFILE=/var/log/huashan/telpher.log
EOF

cat << EOF > /etc/default/door
CFGFILE=/srv/huashan/config/development.ini
LOGFILE=/var/log/huashan/door.log
EOF

systemctl daemon-reload

systemctl enable broadcast.service
systemctl restart broadcast.service
systemctl status broadcast.service

systemctl enable telpher.service
systemctl restart telpher.service
systemctl status telpher.service

systemctl enable cloud.service
systemctl restart cloud.service
systemctl status cloud.service

systemctl enable door.service
systemctl restart door.service
systemctl status door.service

systemctl enable homeassistant.service
systemctl restart homeassistant.service
systemctl status homeassistant.service

cp /etc/rc.local /etc/rc.local.old
cat  /srv/huashan/rc.local > /etc/rc.local
