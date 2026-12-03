import asyncio
import os

import aiomysql
from dotenv import load_dotenv

# 从项目根目录的 .env 读取数据库密码（密码不写进代码，.env 已被 .gitignore 忽略）
load_dotenv()
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")


# 从池子里借用连接来执行 SQL
async def run_sql_with_pool(pool, sql, task_name):
    print(f"[{task_name}] 开始执行...")

     # async with 会自动从池子拿连接，用完自动归还
    # 通过accquire方法从连接池中获得一个对象
    async with pool.acquire() as conn:
        # 通过cursor方法获取一个游标对象
        async with conn.cursor() as cur:
            # 通过显示的创建游标对象，然后调用execute方法执行SQL
            await cur.execute(sql)
            # 等待游标获取的所有结果
            result = await cur.fetchall()
            print(f"[{task_name}] 查询结果: {result}")
    print(f"[{task_name}] 执行结束。")
async def main():
    # 1. 创建全局连接池
    pool = await aiomysql.create_pool(
        host='127.0.0.1',
        port=3306,
        user='root',
        password=MYSQL_PASSWORD,
        db='mysql',
        minsize=1,  # 池子最小连接数
        maxsize=5  # 池子最大连接数（决定了你的最大并发数）
    )

    sql1 = "select id from my_second_db.emp"
    sql2 = "select name from my_second_db.emp"

    try:
        #将两个任务转换为task
        await asyncio.gather(
            run_sql_with_pool(pool, sql1, "任务A"),
            run_sql_with_pool(pool, sql2, "任务B")
        )
    finally:
        # 将pool的状态设置为关闭，运行时间很快，所以设置为一个同步操作
        pool.close()
        #等待连接池关闭
        await pool.wait_closed()
        print("连接池已完全关闭。")

        # 关键：给事件循环一点点时间去真正处理完关闭信号
        await asyncio.sleep(0.1)



if __name__ == '__main__':
    asyncio.run(main())