# Home Assistant

## Xiaomi 推送

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/ask -m "欢迎乘坐华山索道"
mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/message -m "欢迎乘坐华山索道"

## 问题收集

mosquitto_sub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /xiaomi/question

## MQ 功能接口

mosquitto_sub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/broadcast
mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/broadcast -m "欢迎乘坐华山索道"
mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/broadcast/f50ba3449d814f6f81dca60c975d3813 -m "欢迎乘坐华山索道"

## 停止词部署

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/stopword/update -m "福田|龙华|清湖|李强"

## 更新索道广播信息

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/telpher/update -m '{"up": {"700": "海拔700米", "800": "海拔800米", "900": "海拔900米"}, "down": {"2000": "海拔2000米", "1500": "海拔1500米", "1200": "海拔1200米"}}'

## 用户引导词

mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 \
-t /homeassistant/prompt/update -m "华山有哪些美食,华山有哪些景点,华山有哪些酒店"


mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 \
-t /homeassistant/prompt/update -m "华山有哪些美食,华山有哪些景点,华山有哪些酒店"


mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/stopword/update -m "QQ音乐|上一首|下一首|起床|专辑播放|倒计时|关灯|关闭|前一首|加湿器|发短信|取消|后一首|声音|定时|导航去|开启|开始|开灯|录音|快进|打扫卫生|打电话|拨打电话|提醒我|插座|搜索|播放|播放电台|收藏歌曲|放歌|断开|新闻|暂停|歌单播放|洗衣机|消毒柜|游戏|灯光|烤箱|热水器|煮饭|电视|电饭煲|确认关机|空调|窗帘|结束|网络|蓝牙|计算|设置|控制|通话|调亮|调暗|输入源|进入|连接|退出|遥控器|酷狗|重启|闹钟|音乐|音量"

### 收集设备

订阅 Topic: /homeassistant/register
数据结构：{"machineId": "f50ba3449d814f6f81dca60c975d3813", "lan": "192.168.0.121", "wan": "39.144.13.247"}

强制推送一次
mosquitto_pub -h localhost -u homeassistant -P fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 -t /homeassistant/register/update -m hello

<https://www.traccar.org/osmand/>

<http://demo.traccar.org:5055/?id=123456&lat={0}&lon={1}&timestamp={2}&hdop={3}&altitude={4}&speed={5}>

id: 413850, time: 2023-07-02 09:30:11, lat: 22.89255, lon: 114.50805, course: 0.0, accuracy: 420.0

<http://8.216.50.196:5055/?id=291379&lat=13.6666&lon=80.23000&timestamp=2016-01-27%2018:55:47&hdop=3&altitude=33&speed=23>
