#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2024-01-30
##############################################
try:
    from openai import OpenAI
    import uvicorn, logging, redis, hashlib, os, sys, json
    from fastapi import FastAPI, Request
    from fastapi.middleware.cors import CORSMiddleware
    import secrets
    from typing import Annotated
    from fastapi import Depends, HTTPException, status
    from fastapi.security import HTTPBasic, HTTPBasicCredentials
    from sse_starlette.sse import EventSourceResponse
    import asyncio
    from multiprocessing import Manager

except ImportError as err:
    print("ImportError: %s" % (err))
    exit()

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger()

try:
    ############### ChatGPT ###############
    HTTP_USERNAME = os.getenv("HTTP_USERNAME", "admin").encode("utf8")
    HTTP_PASSWORD = os.getenv("HTTP_PASSWORD", "admin").encode("utf8")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ############### Redis ###############
    REDIS_HOST = os.getenv("REDIS_HOST", "dev.aigcsst.cn")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB = int(os.getenv("REDIS_DB", 0))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "passw0rd")
    REDIS_EXPIRE = os.getenv("REDIS_EXPIRE", 60 * 60 * 24)
    ############### MQTT ###############
    MQTT_USERNAME = os.getenv("MQTT_USERNAME", "homeassistant")
    MQTT_PASSWORD = os.getenv(
        "MQTT_PASSWORD",
        "fag9iaTaix8nah7iuz1ileSheiRahs0ohL2cheenai7nua3sohjohfoch9Aedai8",
    )
    MQTT_HOSTNAME = os.getenv("MQTT_HOSTNAME", "dev.aigcsst.cn")
    MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
except Exception as e:
    log.error(e)

security = HTTPBasic()


def auth(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    current_username_bytes = credentials.username.encode("utf8")
    correct_username_bytes = HTTP_USERNAME
    is_correct_username = secrets.compare_digest(
        current_username_bytes, correct_username_bytes
    )
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = HTTP_PASSWORD
    is_correct_password = secrets.compare_digest(
        current_password_bytes, correct_password_bytes
    )

    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


app = FastAPI(
    title="人工智能问答系统",
    description="人工智能、向量数据库、知识问答系统",
    dependencies=[Depends(auth)],
)

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


api_key = OPENAI_API_KEY
openAI = OpenAI(api_key=api_key)
log.info("OPENAI_API_KEY configured: %s", bool(OPENAI_API_KEY))

cache = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD,
    decode_responses=True,
)

prefix = "chatgpt"
model = ""


@app.get("/")
async def index():
    try:
        return {"status": True, "msg": "helloworld!!!"}
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


# @app.get("/who")
# def who(username: Annotated[str, Depends(auth)]):
#     return {"username": username}


@app.put(
    "/cache/flushdb",
    summary="清空缓存",
    description="清空 Redis 所有 DB 缓存",
    tags=["Cache"],
)
async def flushdb():
    try:
        status = cache.flushdb()
        response = {"status": status, "msg": "Reset cache"}
        log.info(response)
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.put(
    "/cache/set",
    summary="设置缓存",
    description=f"设置缓存，默认过期时间是 {REDIS_EXPIRE}",
    tags=["Cache"],
)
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


@app.put(
    "/cache/get", summary="查询缓存", description="通过问题查询缓存状态", tags=["Cache"]
)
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


def chatgpt(content, stream=False):
    model = "gpt-4"
    # model="gpt-3.5-turbo"
    # messages=[{"role": "user", "content": question + additional}]
    try:
        response = openAI.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": content}],
            temperature=0,
            stream=stream,
        )

        if stream:
            return response
        else:
            # log.info(response)
            content = response.choices[0].message.content
            # logging.debug(f"Chatgpt: {content}")
            return content

    except Exception as e:
        log.error(e)

    return None


@app.get(
    "/ask/chatgpt",
    summary="ChatGPT 本地查询接口",
    description="只能在外国服务器上使用",
    tags=["ChatGPT"],
)
async def ask(question: str, additional: str = ""):
    try:
        answer = chatgpt(question + additional)
        response = {
            "status": True,
            "msg": model,
            "question": question,
            "answer": answer,
            "additional": additional,
        }
        # mqtt("chatgpt/logging", str(response))
        log.info(response)
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get(
    "/ask/cache_chatgpt",
    summary="Node Red 境外接口",
    description="只能在外国服务器上调用",
    tags=["ChatGPT"],
)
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
            answer = chatgpt(question)
            hit = f"ChatGPT"
            if answer:
                cache.set(key, answer)
                cache.expire(key, REDIS_EXPIRE)
                log.info(f"Cache set: {question}, key: {key}, value : {answer}")
        response = {"status": True, "msg": hit, "question": question, "answer": answer}
        # mqtt("chatgpt/logging", str(response))
        return response
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get(
    "/chatgpt/stream",
    summary="ChatGPT SSE 流式返回",
    description="每次返回一句",
    tags=["Cloud"],
)
async def stream(content: str, request: Request):
    # mqtt("chatgpt/stream", text)
    log.debug(f"Stream: {content}")

    async def sse(content: str, request: Request):
        response = chatgpt(content, stream=True)
        for chunk in response:
            # log.debug(chunk)
            if await request.is_disconnected():
                log.info("OpenAI 连接已中断")
                break

            content = chunk.choices[0].delta.content
            if content is not None:
                yield content

            # await asyncio.sleep(0.01)

    return EventSourceResponse(content=sse(content, request))


@app.get(
    "/chatgpt/stream/sentence",
    summary="ChatGPT SSE 流式返回",
    description="每次返回一段话",
    tags=["Cloud"],
)
async def sentence(content: str, symbol: str , request: Request):
    # mqtt("chatgpt/stream", text)
    log.info(f"Stream: {content}")
    response = chatgpt(content, stream=True)
    if symbol:
        symbols = list(symbol)
    else:
        symbols = ["，", "。", "！", "？"]

    # manager = Manager()
    # share = manager.list()

    async def sse(request: Request):
        sentence = []
        for chunk in response:
            if await request.is_disconnected():
                log.info("OpenAI 连接已中断")
                break

            content = chunk.choices[0].delta.content
            if content:
                # content = content.strip()
                sentence.append(content)
                # log.info(f"content: {content} , sentence: {sentence}")
                for symbol in symbols:
                    # log.info(f"symbol: {content.find(symbol)}")
                    if content.find(symbol) != -1:
                        segment = "".join(sentence)
                        sentence = []
                        log.info(segment)
                        yield segment

            # await asyncio.sleep(0.1)
        if sentence:
            yield "".join(sentence)

    return EventSourceResponse(content=sse(request))


# def mqtt(topic, msg):
#     import random

#     hostname = MQTT_HOSTNAME
#     username = MQTT_USERNAME
#     password = MQTT_PASSWORD
#     port = MQTT_PORT
#     try:
#         client_id = f"chatgpt-{random.randint(0, 1000)}"
#         auth = {"username": username, "password": password}
#         publish.single(
#             topic,
#             payload=msg,
#             qos=2,
#             retain=False,
#             hostname=hostname,
#             port=port,
#             client_id=client_id,
#             keepalive=60,
#             will=None,
#             auth=auth,
#             tls=None,
#             protocol=client.MQTTv5,
#             transport="tcp",
#         )
#         log.info(f"Cloud MQTT topic: {topic}, msg: {msg}")
#     except Exception as err:
#         log.error(f"MQTT {err}")

# a = 10
# def test(a):
#     a = 100

# test(a)
# print(a)
