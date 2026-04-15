#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-07-07
##############################################
try:
    import openai
    import uvicorn, logging, redis, hashlib, os, sys, json
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from paho.mqtt import client, publish
    import secrets
    from typing import Annotated
    from fastapi import Depends, HTTPException, status
    from fastapi.security import HTTPBasic, HTTPBasicCredentials

except ImportError as err:
    print("ImportError: %s" % (err))
    exit()

logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
log = logging.getLogger()

try:
    ############### ChatGPT ###############
    HTTP_USERNAME = os.getenv("HTTP_USERNAME", "admin").encode("utf8")
    HTTP_PASSWORD = os.getenv("HTTP_PASSWORD", "admin").encode("utf8")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ############### Redis ###############
    REDIS_HOST = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_DB", 0))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "passw0rd")
    REDIS_EXPIRE = os.getenv("REDIS_EXPIRE", 60 * 60 * 24)
    ############### MQTT ###############
    MQTT_USERNAME = os.getenv("MQTT_USERNAME", "homeassistant")
    MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8")
    MQTT_HOSTNAME = os.getenv("MQTT_HOSTNAME", "dev.aigcsst.cn")
    MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
except Exception as e:
    log.error(e)

security = HTTPBasic()


def auth(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    current_username_bytes = credentials.username.encode("utf8")
    correct_username_bytes = HTTP_USERNAME
    is_correct_username = secrets.compare_digest(current_username_bytes, correct_username_bytes)
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = HTTP_PASSWORD
    is_correct_password = secrets.compare_digest(current_password_bytes, correct_password_bytes)

    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


app = FastAPI(title="人工智能问答系统", description="人工智能、向量数据库、知识问答系统", dependencies=[Depends(auth)])

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


openai.api_key = OPENAI_API_KEY
log.info(f"OPENAI_API_KEY={OPENAI_API_KEY}")

cache = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PASSWORD, decode_responses=True)

prefix = "chatgpt"
model = ""


@app.get("/")
async def index():
    try:
        return {"status": True, "msg": "helloworld!!!"}
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get("/who")
def who(username: Annotated[str, Depends(auth)]):
    return {"username": username}


@app.put("/cache/flushdb", summary="清空缓存", description="清空 Redis 所有 DB 缓存", tags=["Cache"])
async def flushdb():
    try:
        status = cache.flushdb()
        response = {"status": status, "msg": "Reset cache"}
        log.info(response)
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.put("/cache/set", summary="设置缓存", description=f"设置缓存，默认过期时间是 {REDIS_EXPIRE}", tags=["Cache"])
async def set(question: str, answer: str, expire: int = REDIS_EXPIRE):
    try:
        digest = hashlib.md5(question.encode(encoding="UTF-8")).hexdigest()
        key = f"{prefix}:{digest}"
        cache.set(key, answer)
        cache.expire(key, expire)
        msg = f"Set cache {question}, {answer}, {expire}"
        log.info(msg)
        return {"status": True, "msg": msg}
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.put("/cache/get", summary="查询缓存", description="通过问题查询缓存状态", tags=["Cache"])
async def get(question: str):
    try:
        digest = hashlib.md5(question.encode(encoding="UTF-8")).hexdigest()
        key = f"{prefix}:{digest}"
        answer = cache.get(key)
        msg = f"get cache {question}, {answer}"
        log.info(msg)
        return {"status": True, "msg": msg}
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


def chatgpt35(question, additional=""):
    model = "gpt-3.5-turbo"
    answer = ""
    try:
        completion = openai.ChatCompletion.create(model=model, messages=[{"role": "user", "content": question + additional}])
        logging.debug(f"Chatgpt: {completion}")
        answer = completion.choices[0].message.content

    except Exception as e:
        log.error(e)

    return answer


def chatgpt4(question, additional=""):
    model = "gpt-4"
    answer = ""
    try:
        completion = openai.ChatCompletion.create(model=model, messages=[{"role": "user", "content": question + additional}])
        logging.debug(f"Chatgpt: {completion}")
        answer = completion.choices[0].message.content

    except Exception as e:
        log.error(e)

    return answer


@app.get("/ask/chatgpt", summary="ChatGPT 本地查询接口", description="只能在外国服务器上使用", tags=["ChatGPT"])
async def chatgpt(question: str, additional: str = ""):
    try:
        answer = chatgpt4(question, additional)
        response = {"status": True, "msg": model, "question": question, "answer": answer, "additional": additional}
        mqtt("chatgpt/logging", str(response))
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get("/ask/cache_chatgpt", summary="Node Red 境外接口", description="只能在外国服务器上调用", tags=["ChatGPT"])
async def cache_chatgpt(question: str):
    try:
        digest = hashlib.md5(question.encode(encoding="UTF-8")).hexdigest()
        # key = hashlib.md5(f"question:{question}".encode(encoding="UTF-8")).hexdigest()
        key = f"{prefix}:{digest}"
        hit = None
        if cache.exists(key) == 1:
            answer = cache.get(key)
            log.info(f"Cache get: {question}, key: {key}, value {answer}")
            hit = "Cache"
        else:
            answer = chatgpt4(question, ",限制在一百字以内")
            hit = f"ChatGPT"
            if answer:
                cache.set(key, answer)
                cache.expire(key, REDIS_EXPIRE)
                log.info(f"Cache set: {question}, key: {key}, value : {answer}")
        response = {"status": True, "msg": hit, "question": question, "answer": answer}
        mqtt("chatgpt/logging", str(response))
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get("chatgpt/logging", summary="ChatGPT 操作日志", description="监听 Topic: chatgpt/logging", tags=["Cloud"])
async def gptlog(text: str):
    mqtt("chatgpt/logging", text)
    return {"status": True, "msg": text}


def mqtt(topic, msg):
    import random

    hostname = MQTT_HOSTNAME
    username = MQTT_USERNAME
    password = MQTT_PASSWORD
    port = MQTT_PORT
    try:
        client_id = f"chatgpt-{random.randint(0, 1000)}"
        auth = {"username": username, "password": password}
        publish.single(topic, payload=msg, qos=2, retain=False, hostname=hostname, port=port, client_id=client_id, keepalive=60, will=None, auth=auth, tls=None, protocol=client.MQTTv5, transport="tcp")
        log.info(f"Cloud MQTT topic: {topic}, msg: {msg}")
    except Exception as err:
        log.error(f"MQTT {err}")


def daemon():
    pid = os.fork()
    if pid > 0:
        sys.exit(0)


if __name__ == "__main__":
    try:
        uvicorn.run(app=app, host="0.0.0.0", port=8080, log_level="info")
    except KeyboardInterrupt:
        print("Crtl+C Pressed. Shutting down.")
