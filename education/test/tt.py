import asyncio

async def count():
    print("One")
    await asyncio.sleep(5)
    # for i in range(1,100):
    #     print(i)
    print("Two")

async def main():
    await asyncio.gather(count(), count(), count())
    # asyncio.gather(count(), count(), count())

print("Begin")
# asyncio.run(main())
async asyncio.run(count())
async asyncio.run(count())
async asyncio.run(count())
print("End")