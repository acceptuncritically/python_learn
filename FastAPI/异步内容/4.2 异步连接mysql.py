#!/usr/bin/env python
# -*- coding:utf-8 -*-
import asyncio
import os

import aiomysql
from dotenv import load_dotenv

# 从项目根目录的 .env 读取数据库密码（密码不写进代码，.env 已被 .gitignore 忽略）
load_dotenv()
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")


async def execute(host, password):
    print("开始", host)
    # 网络IO操作: 先去连接对应host，遇到IO则自动切换任务
    conn = await aiomysql.connect(
        host=host,
        port=3306,
        user='root',
        password=password,
        db='mysql'
    )

    # 网络IO操作: 获取游标，遇到IO会自动切换任务
    cur = await conn.cursor()

    # 网络IO操作: 执行SQL，遇到IO会自动切换任务
    await cur.execute("SELECT Host, User FROM user")

    # 网络IO操作: 获取数据，遇到IO会自动切换任务
    result = await cur.fetchall()
    print(f"[{host}] 查询结果: {result}")

    # 网络IO操作: 关闭游标
    await cur.close()
    conn.close()
    print("结束", host)


async def main():
    task_list = [
        execute('127.0.0.1', MYSQL_PASSWORD),
        execute('', MYSQL_PASSWORD)
    ]

    # 使用 asyncio.gather 并发运行任务
    await asyncio.gather(*task_list)

if __name__ == '__main__':
    # 运行事件循环
    asyncio.run(main())