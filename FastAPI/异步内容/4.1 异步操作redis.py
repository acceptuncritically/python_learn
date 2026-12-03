# 在使用python代码操作redis时，链接/断开/操作都是网络IO
# pip install aioredis

import asyncio
import aioredis
async def execute(address,password):
    print(f'开始执行{address}')
    #网络IO操作，创建redis连接
    redis=await aioredis.create_redis(address,password=password)
    #网络IO请求：在redis中设置哈希值car，内部再设三个键值对，redis={car:{key1:1,key2:2,key3:3}}
    await redis.hmset_dict('car',key1=1,key2=2,key3=3)
    #网络IO操作：去redis中获取值
    result=await redis.hgetall('car',encoding='utf-8')
    print(f'结果为{result}')
    redis.close()
    #网络IO操作：关闭redis
    await redis.wait_closed()
    print(f'结束执行{address}')
asyncio.run(execute('redis://127.0.0.1:6379','123456'))
