import aiohttp
import asyncio
async def fetch(session,url):
    print('发送请求',url)
    #是否要检查ssl证书
    async with session.get(url,verify_ssl=True) as response:
        content=await response.content.read()
        file_name=url.rsplit('/')[-1]
        with open(file_name,mode='wb') as file_object:
            file_object.write(content)
        print('下载完成',url)
async def main():
    async with aiohttp.ClientSession() as session:
        url_list=[
        'https://olimg.3dmgame.com/uploads/images/xiaz/2026/0525/1779687397991.png',
        'https://img.haowallpaper.com/cache_file/2026_06_29_file/19241557263537024.png',
        ]
        tasks=[asyncio.create_task(fetch(session,url)) for url in url_list ]
        await asyncio.wait(tasks)
if __name__=='__main__':
    asyncio.run(main())
