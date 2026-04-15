# chatgpt

#### 介绍

#### 软件架构

docker run --name redis -v /var/lib/redis:/data -p 6379:6379 -d redis redis-server --appendonly yes

#### 手工安装教程

```bash
docker login

docker push netkiller/chatgpt

docker build --tag netkiller/chatgpt:latest .
docker stop chatgpt
docker rm chatgpt
docker run --name chatgpt --restart=unless-stopped -d --network host \
-e OPENAI_API_KEY=$OPENAI_API_KEY \
-e REDIS_HOST=dev.aigcsst.cn \
-e REDIS_PASSWORD=0E8AAA08 \
-e MQTT_HOSTNAME=dev.aigcsst.cn \
-e MQTT_USERNAME=homeassistant \
-e MQTT_PASSWORD=fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8 \
netkiller/chatgpt:1.0.2

docker logs -f chatgpt

docker build --tag netkiller/chatgpt:ipv6 .
docker run --name chatgpt --restart=unless-stopped -d -p 8088:8080 \
-e OPENAI_API_KEY=$OPENAI_API_KEY \
netkiller/chatgpt:ipv6
```

#### 使用说明

```bash
curl -XPOST -d"query=netkiller" http://localhost:8080/query

[root@chatgpt huashan]# curl 'http://localhost:8080/ask/chatgpt?question=test'
```

#### 接口地址

```
curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@localhost:8080/'


curl 'http://gpt.aigcsst.com:8080/ask/chatgpt?question=test'

curl 'http://gpt.aigcsst.com:8080/ask/cache_chatgpt?question=test'


curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.com:8080/ask/cache_chatgpt?question=test'

curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.cn:8080/ask/chatgpt?question=test'
{"status":true,"msg":"","question":"test","answer":"Hello! How can I assist you today?","additional":""}⏎                                        

```

流式返回

```shell

neo@MacBook-Pro-M2 ~/w/chatgpt (master)> curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.cn:8080/chatgpt/stream?content=test'
data: 

data: Hello

data: !

data:  How

data:  can

data:  I

data:  assist

data:  you

data:  today

data: ?

```

#### Ipv6

```

curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@[::1]:8088/ask/cache_chatgpt?question=test'

[root@chatgpt huashan]# curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@[::1]:8080/chatgpt/stream?content=test'
data: 

data: Hello

data: !

data:  How

data:  can

data:  I

data:  assist

data:  you

data:  today

data: ?

curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@ipv6.aigcsst.cn:8080/chatgpt/stream?content=test'
curl 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@ipv6.aigcsst.cn:8080/chatgpt/stream/sentence?content=test'
http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@ipv6.aigcsst.cn:8080/chatgpt/stream/sentence?content=%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E4%B8%AD%E5%9B%BD%E5%B9%B4

http://ipv6.aigcsst.cn:8080/chatgpt/stream/sentence?content=%E4%BB%8B%E7%BB%8D%E4%B8%80%E4%B8%8B%E4%B8%AD%E5%9B%BD%E5%B9%B4&symbol=%E3%80%82

[root@netkiller ~]# time curl -6 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.cn:8080/chatgpt/stream?content=test'
data: 

data: Hello

data: !

data:  How

data:  can

data:  I

data:  assist

data:  you

data:  today

data: ?


real 0m3.614s
user 0m0.003s
sys 0m0.002s
[root@netkiller ~]# time curl -4 'http://admin:uPQKFe98IQRyRyyecbIwZCzgVGjbW2Ha@gpt.aigcsst.cn:8080/chatgpt/stream?content=test'
data: 

data: Hello

data: !

data:  How

data:  can

data:  I

data:  assist

data:  you

data:  today

data: ?


real 0m3.052s
user 0m0.003s
sys 0m0.002s


```
