# 安装方法

docker login
docker build --tag netkiller/broadcast .
docker push netkiller/broadcast

docker stop broadcast
docker rm broadcast
docker run --name broadcast --restart=unless-stopped -d netkiller/broadcast

## 广播测试

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/message -m "欢迎乘坐华山索道"

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/chatgpt -m "欢迎乘坐华山索道"
