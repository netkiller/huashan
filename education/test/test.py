# import time


# def hello():
#     time.sleep(1)


# def run():
#     for i in range(5):
#         hello()
#         print("Hello World:%s" % time.time())


# if __name__ == "__main__":
#     run()


import time
import asyncio


# 定义异步函数
async def hello():
    print("Hello World:%s" % time.time())
    # 必须使用await，不能使用yield from；如果是使用yield from ，需要采用@asyncio.coroutine相对应
    await asyncio.sleep(1)
    print("Hello wow World:%s" % time.time())


def run():
    tasks = []
    for i in range(5):
        tasks.append(hello())
    loop = asyncio.get_event_loop()
    loop.run_until_complete(asyncio.wait(tasks))


if __name__ == "__main__":
    run()
