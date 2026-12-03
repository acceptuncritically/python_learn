import asyncio
import os

import aiomysql
from dotenv import load_dotenv

# 从项目根目录的 .env 读取数据库密码（密码不写进代码，.env 已被 .gitignore 忽略）
load_dotenv()
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")


async def main():
    pool=await aiomysql.create_pool(
        host='127.0.0.1',
        port=3306,
        user='root',
        password=MYSQL_PASSWORD,
        db='mysql',
        minsize=1,
        maxsize=5
    )
    sql1 = "select id from my_second_db.emp"
    sql2 = "select name from my_second_db.emp"

    await asyncio.gather(run_with_pool(pool, sql1), run_with_pool(pool, sql2))
    pool.close()
    print("所有任务执行完成")
    await pool.wait_closed()
    await asyncio.sleep(0.1)
async def run_with_pool(pool, sql):
    print('正在执行内容')
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(sql)
            result = await cur.fetchall()
            print(result)

if __name__ == '__main__':
    asyncio.run(main())
