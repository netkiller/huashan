#!/usr/bin/env python
# -*- coding: utf-8 -*-
##############################################
# Home	: https://www.netkiller.cn
# Author: Neo <netkiller@msn.com>
# Upgrade: 2023-07-07
##############################################
try:
    import logging
    from hashlib import md5
    from config import REDIS_HOST, REDIS_PORT, REDIS_DB, REDIS_PASSWORD, REDIS_EXPIRE
    from redis import Redis

except ImportError as err:
    print("ImportError: %s" % (err))
    exit()


class Cache:
    def __init__(self, cache=None) -> None:
        self.log = logging.getLogger(__class__.__name__)
        self.cache = Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PASSWORD, decode_responses=True)

    def flushall(self):
        try:
            self.cache.flushall()
            self.log.info("Reset cache")
            return {"status": True, "msg": "Reset cache"}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    # def flushdb(self):
    #     try:
    #         status = self.cache.flushdb()
    #         response = {"status": status, "msg": "Reset cache"}
    #         self.log.info(response)
    #         return response
    #     except Exception as e:
    #         self.log.error(e)
    #         return {"status": False, "msg": repr(e)}

    def flushdb(self, db: int = 0):
        try:
            self.cache.select(db)
            status = self.cache.flushdb()
            response = {"status": status, "msg": f"flushdb: {db}"}
            self.log.info(response)
            return response
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def set(self, question: str, answer: str, expire: int = REDIS_EXPIRE):
        try:
            key = md5(question.encode(encoding="UTF-8")).hexdigest()
            self.cache.set(key, answer)
            self.cache.expire(key, expire)
            msg = f"Set cache {question}, {answer}, {expire}"
            self.log.info(msg)
            return {"status": True, "msg": msg}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}

    def get(self, question: str):
        try:
            key = md5(question.encode(encoding="UTF-8")).hexdigest()
            answer = self.cache.get(key)
            msg = f"get cache {question}, {answer}"
            self.log.info(msg)
            return {"status": True, "msg": msg}
        except Exception as e:
            self.log.error(e)
            return {"status": False, "msg": repr(e)}
