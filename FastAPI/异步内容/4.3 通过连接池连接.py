import asyncio
import aiomysql


# 从池子里借用连接来执行 SQL
async def run_sql_with_pool(pool, sql, task_name):
    print(f"[{task_name}] 开始执行...")
     # async with 会自动从池子拿连接，用完自动归还
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(sql)
            result = await cur.fetchall()
            print(f"[{task_name}] 查询结果: {result}")
    print(f"[{task_name}] 执行结束。")
async def main():
    # 1. 创建全局连接池
    pool = await aiomysql.create_pool(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='331721',
        db='mysql',
        minsize=1,  # 池子最小连接数
        maxsize=5  # 池子最大连接数（决定了你的最大并发数）
    )

    sql1 = "select id from my_second_db.emp"
    sql2 = "select name from my_second_db.emp"

    try:
        await asyncio.gather(
            run_sql_with_pool(pool, sql1, "任务A"),
            run_sql_with_pool(pool, sql2, "任务B")
        )
    finally:
        # 确保即使出错，连接池也能被正确关闭
        pool.close()
        await pool.wait_closed()
        print("连接池已完全关闭。")
        # 关键：给事件循环一点点时间去真正处理完关闭信号
        await asyncio.sleep(0.1)



if __name__ == '__main__':
    asyncio.run(main())