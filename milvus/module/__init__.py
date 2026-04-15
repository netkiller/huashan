#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-07-07
##############################################
try:
    from paho.mqtt import client, publish
    from hashlib import sha1, md5
    from urllib.parse import urlencode
    from module.chatgpt import ChatGPT
    import json, requests, time, logging
    from config import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD, REDIS_EXPIRE
    from config import API_KEY, SECRET_KEY
    from config import MILVUS_DISTANCE
    from module.xfyun import TextModeration

    from redis import Redis

except ImportError as err:
    print("ImportError: %s" % (err))
    exit()


class QuestionAnswer:
    def __init__(self, cache=None) -> None:
        self.log = logging.getLogger(__class__.__name__)
        self.cache = Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PASSWORD, decode_responses=True)
        # self.cache = cache

    def setMilvus(self, milvus):
        self.milvus = milvus

    def search(self, question: str, additional: str = None):
        try:
            # 记录起始时间
            start_time = time.time()

            # if collection == "huashan":
            #     self.cache.select(0)
            # else:
            #     self.cache.select(1)
            digest = md5(question.encode(encoding="UTF-8")).hexdigest()
            key = f"question:{digest}"
            distance = None
            ratio = None
            if self.cache.exists(key) == 1:
                answer = self.cache.get(key)
                self.log.info(f"Cache get: {question}, key: {key}, value {answer}")
                model = "Cache"
            else:
                gpt = ChatGPT()

                # res = self.milvus.search(question, 1)
                data = self.milvus.searchPerfect(question)
                res = data["perfect"]
                if res:
                    answer = res["answer"]
                    # self.log.info(f"Vector search result {answer}")
                    model = "Vector"
                    distance = res["distance"]
                    ratio = res["ratio"]
                # elif float(res["distance"]) > float(MILVUS_DISTANCE):
                #     self.log.info(f"Vector distance {res['distance']} > {MILVUS_DISTANCE}")
                #     answer = gpt.chatgpt_url(question, additional)
                #     # answer = chatgpt35(question, additional)
                #     model = "ChatGPT"
                else:
                    answer = gpt.chatgpt_url(question, additional)
                    model = "ChatGPT"
                if answer:
                    self.cache.set(key, answer)
                    self.cache.expire(key, REDIS_EXPIRE)
                    self.log.info(f"Cache set: {question}, key: {key}, value : {answer}")

            # 记录结束时间
            end_time = time.time()

            # 计算函数执行时间
            execution_time = end_time - start_time
            response = {"status": True, "msg": f"执行时间 {execution_time} 秒", "question": question, "answer": answer, "model": model, "distance": distance, "ratio": ratio}
            self.mqtt("/xiaomi/question", json.dumps(response))
            self.log.debug(response)
        except Exception as e:
            self.log.error(f"Search Exception: {e}")
            response = {"status": False, "msg": repr(e)}

        return response

    def mqtt(self, topic, msg):
        from config import MQTT_HOSTNAME, MQTT_USERNAME, MQTT_PASSWORD, MQTT_PORT
        import random

        hostname = MQTT_HOSTNAME
        username = MQTT_USERNAME
        password = MQTT_PASSWORD
        port = MQTT_PORT
        try:
            client_id = f"cloud-{random.randint(0, 1000)}"
            auth = {"username": username, "password": password}
            publish.single(topic, payload=msg, qos=2, retain=False, hostname=hostname, port=port, client_id=client_id, keepalive=60, will=None, auth=auth, tls=None, protocol=client.MQTTv5, transport="tcp")
            self.log.debug(f"Cloud MQTT topic: {topic}, msg: {msg.encode()}")
        except Exception as err:
            self.log.error(f"MQTT {err}")

    def badwords(self, question: str):
        try:
            self.cache.select(0)
            digest = md5(f"{question}".encode(encoding="UTF-8")).hexdigest()
            key = f"badwords:{digest}"
            if self.cache.exists(key) == 1:
                status = json.loads(self.cache.get(key))
                self.log.info(f"Badwords Cache hit: {question}, key: {key}, value {status}")
                return status
            else:
                params = {"grant_type": "client_credentials", "client_id": API_KEY, "client_secret": SECRET_KEY}
                token = str(requests.post(url="https://aip.baidubce.com/oauth/2.0/token", params=params).json().get("access_token"))
                payload = urlencode({"text": question})
                headers = {"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"}
                response = requests.request("POST", url="https://aip.baidubce.com/rest/2.0/solution/v1/text_censor/v2/user_defined?access_token=" + token, headers=headers, data=payload)
                result = response.json()

                if "conclusion" in result and result["conclusion"] == "不合规":
                    status = {"status": False, "msg": "不合规", "cache": True, "question": question, "answer": "哎呀，问题太过敏感，请换一种提问方式", "model": "baidu", "data": result}
                else:
                    status = {"status": True, "msg": "合规", "cache": True, "question": question, "answer": "", "model": "baidu", "data": result}

                self.cache.set(key, json.dumps(status))
                self.cache.expire(key, REDIS_EXPIRE)
                status["cache"] = False
                self.log.info(f"Badwords: ({response.status_code}, {response.reason}), Cache set: {result}")
                return status
        except Exception as e:
            self.log.error(f"Badwords exception: {e}")
            return {"status": False, "msg": repr(e)}

    def xfyun_badwords(self, question: str):
        try:
            from config import XFYUN_APPID, XFYUN_APIKEY, XFYUN_APISECRET

            self.cache.select(0)
            digest = md5(f"{question}".encode(encoding="UTF-8")).hexdigest()
            key = f"badwords:{digest}"
            if self.cache.exists(key) == 1:
                status = json.loads(self.cache.get(key))
                self.log.info(f"Badwords Cache hit: {question}, key: {key}, value {status}")
                return status
            else:
                appId = XFYUN_APPID
                apiKey = XFYUN_APIKEY
                apiSecret = XFYUN_APISECRET
                textModeration = TextModeration(appId, apiKey, apiSecret)
                response = textModeration.text_moderate(question)

                jsonObject = json.loads(response)
                result = jsonObject["data"]["result"]

                if jsonObject["data"]["result"]["suggest"] == "block":
                    status = {"status": True, "msg": result, "question": question, "badwords": True}
                else:
                    status = {"status": False, "msg": result, "question": question, "badwords": False}

                self.cache.set(key, json.dumps(status))
                self.cache.expire(key, REDIS_EXPIRE)
                self.log.info(f"Badwords Cache set: {result}")
                return status
        except Exception as e:
            self.log.error(f"Badwords exception: {e}")
            return {"status": False, "msg": repr(e)}
