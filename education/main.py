#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Create: 2023-10-25
# Upgrade: 2023-10-25
##############################################
import os, sys

# module = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# # print(module)
# sys.path.insert(0, ".")
# sys.path.insert(0, module)

try:
    import os, logging, sys
    from secrets import compare_digest

    # from urllib.parse import urlencode
    # from hashlib import sha1
    # from base64 import b64decode
    from typing import Annotated

    from fastapi import FastAPI, Request, Form
    from fastapi.middleware.cors import CORSMiddleware

    # from fastapi.responses import PlainTextResponse
    from fastapi import Depends, HTTPException
    from fastapi.security import HTTPBasic, HTTPBasicCredentials

    from config import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD, REDIS_EXPIRE

    from contextlib import asynccontextmanager

    from fastapi_cache import FastAPICache
    from fastapi_cache.backends.redis import RedisBackend
    from fastapi_cache.decorator import cache
    from redis import asyncio as aioredis


except ImportError as err:
    print(f"{__file__} ImportError: {err}")
    exit()

# try:
# import coloredlogs

# coloredlogs.install(level="INFO")
logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s %(levelname)-5s %(message)s [%(module)s.%(name)s.%(funcName)s: %(lineno)d]",
    datefmt="%Y-%m-%d %H:%M:%S",
)
# except Exception as e:
#     print(e)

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


app = FastAPI(title="智语灵犀", description="人工智能智力开发系统")

origins = ["*"]
# origins = ["http://localhost:8080"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # allow_origin_regex="https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     redis = aioredis.from_url(
#         f"redis://{REDIS_HOST}",
#         db=REDIS_DB,
#         password=REDIS_PASSWORD,
#         encoding="utf8",
#         decode_responses=True,
#     )
#     FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")


@app.on_event("startup")
async def startup():
    redis = aioredis.from_url(
        f"redis://{REDIS_HOST}",
        db=5,
        password=REDIS_PASSWORD,
        encoding="utf8",
        decode_responses=True,
    )
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache", expire=REDIS_EXPIRE)

@app.get("/")
@cache()
async def index():
    return {"status": True, "msg": "helloworld!!!"}


@app.get("/who", dependencies=[Depends(auth)])
@cache(expire=60)
def read_current_user(username: Annotated[str, Depends(auth)]):
    return {"username": username}


@app.get("/test/log")
async def log():
    logger = logging.getLogger(__name__)
    logger.critical("critical")
    logger.error("error")
    logger.warn("warn")
    logger.info("info")
    logger.debug("debug")
    return {"hello": "world"}


from routers import android, member, story, picture, smartsuperv, album, picturebook

app.include_router(android.router)
app.include_router(story.router)
app.include_router(picture.router)
app.include_router(smartsuperv.router)
app.include_router(album.router)
app.include_router(member.router)
app.include_router(picturebook.router)
