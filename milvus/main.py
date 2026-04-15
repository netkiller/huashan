#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-10-14
##############################################
try:
    import logging, os, sys, json
    from secrets import compare_digest
    from urllib.parse import urlencode
    from fastapi import FastAPI, Request, Form
    from fastapi.middleware.cors import CORSMiddleware
    from module.milvus import Milvus
    from hashlib import sha1
    from fastapi.responses import PlainTextResponse
    from base64 import b64decode

    from typing import Annotated
    from fastapi import Depends, HTTPException, status
    from fastapi.security import HTTPBasic, HTTPBasicCredentials
    from module.chatgpt import ChatGPT
    from config import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD, REDIS_EXPIRE

    from module import QuestionAnswer

    from fastapi_cache import FastAPICache
    from fastapi_cache.backends.redis import RedisBackend
    from fastapi_cache.decorator import cache

    from redis import asyncio as aioredis

except ImportError as err:
    print("ImportError: %s" % (err))
    exit()

security = HTTPBasic()


def auth(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    current_username_bytes = credentials.username.encode("utf8")
    correct_username_bytes = b"admin"
    is_correct_username = compare_digest(current_username_bytes, correct_username_bytes)
    current_password_bytes = credentials.password.encode("utf8")
    correct_password_bytes = b"admin"
    is_correct_password = compare_digest(current_password_bytes, correct_password_bytes)
    if not (is_correct_username and is_correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


app = FastAPI(title="人工智能问答系统", description="人工智能、向量数据库、知识问答系统", dependencies=[Depends(auth)])

log = logging.getLogger()
logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(asctime)s %(levelname)-5s [%(module)s.%(name)s.%(funcName)s: %(lineno)d] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # allow_origin_regex="https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

qa = QuestionAnswer(None)
milvus = Milvus()
qa.setMilvus(milvus)
gpt = ChatGPT()

redis = aioredis.from_url(f"redis://{REDIS_HOST}", db=REDIS_DB, password=REDIS_PASSWORD, encoding="utf8", decode_responses=True)


@app.on_event("startup")
async def startup():
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")


@app.get("/")
@cache()
async def index():
    try:
        return {"status": True, "msg": "helloworld!!!"}
    except Exception as e:
        log.error(e)
        return {"status": False, "msg": repr(e)}


@app.get("/who")
@cache(expire=60)
def read_current_user(username: Annotated[str, Depends(auth)]):
    return {"username": username}


@app.get("/milvus/bert", summary="生成向量数据", description=f"生成向量数据", tags=["Milvus"])
@cache(expire=60)
async def bert(text: str):
    return milvus.getBert(text)


@app.post("/milvus/create", summary="创建向量数据库", description=f"只能运行一次", tags=["Milvus"])
async def create(db_name: str = Form()):
    return milvus.createDatabase(db_name)


@app.delete("/milvus/drop", summary="销毁向量数据库", description=f"销毁之后，数据清空", tags=["Milvus"])
async def drop(db_name: str = Form()):
    return milvus.dropDatabase(db_name)


@app.post("/milvus/collection", summary="初始化QA表", description=f"初始化QA表", tags=["Milvus"])
async def createCollection(db_name: str = Form()):
    if db_name:
        milvus.using_database(db_name)
    return milvus.createCollection()


@app.post("/milvus/db/list", summary="数据库列表", description=f"查看数据库列表", tags=["Milvus"])
async def dblist():
    return milvus.listDatabase()


@app.post("/milvus/insert/answer", summary="插入数据", description=f"插入数据到向量数据库", tags=["Huashan"])
async def insert(id: int = Form(), answer: str = Form()):
    milvus.using_database("default")
    return milvus.insertAnswer(id, answer)


@app.post("/milvus/insert/question", summary="插入数据", description=f"插入数据到向量数据库", tags=["Huashan"])
async def insert(id: int = Form(), question: str = Form(), answerId: int = Form()):
    milvus.using_database("default")
    return milvus.insertQuestion(id, question, answerId)


@app.get("/milvus/search", summary="搜索数据", description=f"搜索向量数据", tags=["Huashan"])
async def search(question: str):
    milvus.using_database("default")
    return milvus.searchVector(question)


@app.delete("/milvus/delete/answer/{id}", summary="删除数据", description=f"删除向量数据库中的数据", tags=["Huashan"])
async def delete(id: int):
    milvus.using_database("default")
    return milvus.deleteAnswer(id)


@app.delete("/milvus/delete/question/{id}", summary="删除数据", description=f"删除向量数据库中的数据", tags=["Huashan"])
async def delete(id: int):
    milvus.using_database("default")
    return milvus.deleteQuestion(id)


@app.get("/milvus/search/prerfect", summary="搜索数据", description=f"搜索向量数据", tags=["Huashan"])
async def search(question: str):
    milvus.using_database("default")
    return milvus.searchPerfect(question)


# Vector 数据管理


@app.post("/vector/{db}/insert/answer", summary="插入数据", description=f"插入数据到向量数据库", tags=["Vector"])
async def insert(db: str, id: int = Form(), answer: str = Form()):
    milvus.using_database(db)
    return milvus.insertAnswer(id, answer)


@app.post("/vector/{db}/insert/question", summary="插入数据", description=f"插入数据到向量数据库", tags=["Vector"])
async def insert(db: str, id: int = Form(), question: str = Form(), answerId: int = Form()):
    milvus.using_database(db)
    return milvus.insertQuestion(id, question, answerId)


@app.get("/vector/{db}/search", summary="搜索数据", description=f"搜索向量数据", tags=["Vector"])
async def search(db: str, question: str):
    milvus.using_database(db)
    return milvus.searchVector(question)


@app.delete("/vector/{db}/delete/answer/{id}", summary="删除数据", description=f"删除向量数据库中的数据", tags=["Vector"])
async def delete(db: str, id: int):
    milvus.using_database(db)
    return milvus.deleteAnswer(id)


@app.delete("/vector/{db}/delete/question/{id}", summary="删除数据", description=f"删除向量数据库中的数据", tags=["Vector"])
async def delete(db: str, id: int):
    milvus.using_database(db)
    return milvus.deleteQuestion(id)


@app.get("/vector/{db}/search/prerfect", summary="搜索数据", description=f"搜索向量数据", tags=["Vector"])
async def search(db: str, question: str):
    milvus.using_database(db)
    return milvus.searchPerfect(question)


@app.post("/vector/{db}/insert/group/question", summary="插入数据", description=f"插入数据到向量数据库", tags=["Vector"])
async def insert(db: str):
    milvus.using_database(db)
    question = ["陈景峰是谁", "陈景峰有哪些作品", "陈景峰住在哪里", "深圳有个人叫陈景峰吗", "Netkiller 手札作者是陈景峰吗", "手札是谁写的"]
    return milvus.insertGroupQuestion(question)


@app.get("/vector/bert", summary="生成向量数据", description=f"生成向量数据", tags=["Vector"])
# @cache(expire=60)
async def bert():
    question = ["陈景峰是谁", "谁是陈景峰", "陈景峰在哪", "深圳陈景峰", "手札谁写的"]
    return milvus.testBert(question)


# @app.get("/milvus/count/{collection}", summary="向量数据统计", description=f"统计向量数据条数", tags=["Milvus"])
# async def count(collection: str):
#     try:
#         count = milvus.countVector(collection)
#         # log.info("Successfully count the number of questions!")
#         return {"status": True, "msg": "数据统计", "collection": collection, "data": count}
#     except Exception as e:
#         log.error(e)
#         return {"status": False, "msg": repr(e)}


# @app.post("/milvus/insert/{collection}", summary="插入数据", description=f"插入数据到向量数据库", tags=["Milvus"])
# async def insert(collection: str, id: int = Form(), question: str = Form(), answer: str = Form()):
#     return milvus.insertVector(collection, id, question, answer)


# @app.get("/milvus/search/{collection}", summary="搜索数据", description=f"搜索向量数据", tags=["Milvus"])
# async def search(collection: str, question: str):
#     return milvus.searchVector(collection, question)


# @app.delete("/milvus/delete/{collection}/{id}", summary="删除数据", description=f"删除向量数据库中的数据", tags=["Milvus"])
# async def delete(collection: str, id: int):
#     return milvus.deleteVector(collection, id)


@app.put("/cache/flushall", summary="清空缓存", description="清空 Redis 所有 DB 缓存", tags=["Cache"])
async def flushall():
    from module.cache import Cache

    cache = Cache()
    return cache.flushall()


@app.put("/cache/flushdb", summary="清空缓存", description="清空 Redis 所有 DB 缓存", tags=["Cache"])
async def flushdb():
    from module.cache import Cache

    cache = Cache()
    return cache.flushdb()


@app.put("/cache/flushdb/{db}", summary="清空缓存", description="清空 Redis 指定 DB 缓存", tags=["Cache"])
async def flushdb(db: int):
    from module.cache import Cache

    cache = Cache()
    return cache.flushdb(db)


# @app.put("/cache/set", summary="设置缓存", description=f"设置缓存，默认过期时间是 {REDIS_EXPIRE}", tags=["Cache"])
# async def set(question: str, answer: str, expire: int = REDIS_EXPIRE):
# @app.put("/cache/get", summary="查询缓存", description="通过问题查询缓存状态", tags=["Cache"])
# async def get(question: str):


@app.get("/chatgpt", summary="ChatGPT 本地查询接口", description="只能在外国服务器上使用", tags=["ChatGPT"])
async def chatgpt(question: str, additional: str = ""):
    return gpt.chatgpt(question, additional)


# @app.post("/search/cache_vector_chatgpt/test", summary="Node Red 境外接口", description="只能在外国服务器上调用", tags=["Home Assistant"])
# async def vector_chatgpt_search(request: Request):
#     question = (await request.body()).decode()
#     return question


@app.get("/chatgpt/singapore", summary="ChatGPT 中国查询接口", description="从国内服务器访问外国服务器", tags=["ChatGPT"])
def singapore(question: str) -> str:
    return gpt.chatgpt_url(question)


@app.post("/search/cache_vector_chatgpt", summary="Node Red 中国接口", description="从国内服务器调用外国服务器", tags=["Home Assistant"])
async def cache_vector_chatgpt(request: Request):
    question = (await request.body()).decode()
    return qa.search(question, ",限制在一百字以内")


@app.get("/search/cache_vector_chatgpt", summary="Node Red 中国接口", description="从国内服务器调用外国服务器", tags=["Home Assistant"])
async def cache_vector_chatgpt(question: str):
    return qa.search(question, ",限制在一百字以内")


@app.get("/ask/cache_badwords_vector_chatgpt", summary="Android GPT-4 接口", description="从国内服务器调用外国服务器", tags=["Home Assistant", "Android"])
# @cache(expire=REDIS_EXPIRE, namespace="android")
async def cache_badwords_vector_chatgpt(question: str):
    badwords = qa.badwords(question)
    if badwords["status"] == True:
        result = qa.search(question, ",限制在一百字以内")
        result["conclusion"] = badwords["data"]["conclusion"]
    else:
        result = badwords
    return result


@app.get("/baidu/badwords", summary="百度 Badwords 接口", description="文本合规检查", tags=["Cloud"])
async def badwords(question: str):
    return qa.badwords(question)


@app.get("/xfyun/badwords", summary="讯飞 Badwords 接口", description="文本合规检查", tags=["Cloud"])
async def xfyun_badwords_restfull(question: str):
    return qa.xfyun_badwords(question)


@app.get("/xfyun/aiui", response_class=PlainTextResponse, summary="讯飞 AIUI 接口", description="后处理，对语音识别和语义理解的结果进行自定义处理。", tags=["Cloud"])
async def signature(signature, timestamp, rand):
    from xfyun import XFYun

    xfyun = XFYun()
    return xfyun.signature(signature, timestamp, rand)


@app.post("/xfyun/aiui", summary="讯飞 AIUI 接口", description="后处理，对语音识别和语义理解的结果进行自定义处理。", tags=["Cloud"])
async def aiui(request: Request):
    from xfyun import XFYun

    # question = (await request.body()).decode()
    data = await request.json()
    # print(data)
    # print(b64decode(data['SessionParams']).decode())
    content = b64decode(data["Msg"]["Content"])
    # print(content.decode())
    qa.mqtt("xfyun/aiui", content)
    # digest = sha1(XFYUN_AIUITOKEN.encode("utf-8")).hexdigest()
    return ""


@app.get("/album/ask/cache_badwords_vector_chatgpt", summary="中国查询接口", description="缓存，黑词，向量，GPT，从国内服务器调用外国服务器", tags=["Album"])
async def album_cache_badwords_vector_chatgpt(question: str):
    badword = qa.xfyun_badwords(question)
    if badword["status"] == True:
        badword["answer"] = ""
        return badword
    result = qa.search("album", question)
    result["badwords"] = False
    return result


@app.get("/album/ask/cache_vector_chatgpt", summary="中国查询接口", description="缓存，向量，GPT，从国内服务器调用外国服务器", tags=["Album"])
async def album_cache_vector_chatgpt(question: str):
    return qa.search("album", question)


def callback(question: str):
    data = qa.search("album", question)
    return data


@app.get("/skill/all", summary="技能中心", description="处理所有技能", tags=["Skill"])
async def skill_all(question: str):
    from module.skill import Skill, ControllerSkillComponent, BibleSkillComponent, ChatGPTSkillComponent

    skill = Skill(question)
    skill.add(ControllerSkillComponent())
    skill.add(BibleSkillComponent())
    gpt = ChatGPTSkillComponent()
    gpt.setCallback(callback)
    skill.add(gpt)
    return skill.matching()


@app.get("/skill/bible", summary="圣经技能", description="只处理圣经技能", tags=["Skill"])
async def skill_bible(question: str):
    from module.skill import Skill, BibleSkillComponent

    skill = Skill(question)
    skill.add(BibleSkillComponent())
    return skill.matching()


@app.get("/skill/chatgpt", summary="Chatgpt技能", description="Cache|Vector|Chatgpt", tags=["Skill"])
async def skill_chatgpt(question: str):
    from module.skill import Skill, ChatGPTSkillComponent

    skill = Skill(question)
    gpt = ChatGPTSkillComponent()
    gpt.setCallback(callback)
    skill.add(gpt)
    return skill.matching()


@app.get("/mqtt/test", summary="MQTT 测试接口", description="发送测试", tags=["Home Assistant"])
async def badwords(text: str):
    qa.mqtt("/xiaomi/question", text)
    return {"status": True, "msg": text}


@app.get("/android/notification", summary="安卓设备通知中心", description="主要用户景区营销信息推送，Topic 定义：<项目>/<场景>/notification，举例：huashan/ropeway/notification", tags=["Android"])
async def notification(topic: str, message: str):
    qa.mqtt(topic, message)
    return {"status": True, "msg": message}
