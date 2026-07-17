from typing import Optional, Any
import redis.asyncio as redis

import json

REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

# 创建 Redis 的连接对象
redis_client = redis.Redis(
    host=REDIS_HOST,           # Redis 服务器的主机地址
    port=REDIS_PORT,           # Redis 端口号
    db=REDIS_DB,               # Redis 数据库编号，0~15
    decode_responses=True,      # 是否将字节数据解码为字符串
    protocol=2
)

# 读取：字符串
async def get_cache(key: str) -> Optional[str]:
    # return await redis_client.get(key)
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败: {e}")
        return None

# 设置 和 读取（字符串 和 列表或字典）"[{}]"
# 读取：列表或字典
async def get_json_cache(key: str):
    try:
        # 1. 拿着 key 去 Redis 里找数据，记得加 await 等待网络响应
        data = await redis_client.get(key)

        # 2. 判断有没有找到数据（如果 Redis 里没这个 key，data 就是 None）
        if data:
            # 3. 💡 核心：把拿到的 JSON 字符串还原成 Python 的字典或列表
            # 注意：原截图里注释写着“# 序列化”，其实这里是把字符串变回对象，应该叫“反序列化”
            return json.loads(data)

            # 4. 如果 data 为空，直接返回 None
        return None

    except Exception as e:
        # 5. 抓取任何可能发生的报错（比如 Redis 挂了，或者拿到的字符串不是标准 JSON 导致解析失败）
        print(f"获取 JSON 缓存失败: {e}")
        # 6. 报错了也别让整个系统崩溃，默默返回 None，让业务代码继续去查 MySQL 就行
        return None

#设置缓存
# 设置缓存 setex(key, expire, value)
# 1. 接收三个参数：键名、要存的值（Any 代表可以是任意类型）、过期时间（默认给个 3600 秒，也就是 1 小时）
async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        # 2. 💡 智能判断：用 isinstance 检查传进来的 value 是不是字典(dict)或者列表(list)
        if isinstance(value, (dict, list)):
            # 3. 如果是字典或列表，Redis 存不了原生的，必须先用 json.dumps 打包成 JSON 字符串
            # ensure_ascii=False 非常关键！不加的话，你存进 Redis 的中文全会变成 \uXXXX 这种乱码
            value = json.dumps(value, ensure_ascii=False)  # 中文正常保存

        # 4. 执行 Redis 的 setex 命令（SET with EXpire 的缩写），一口气把 键、过期时间、值 全部存好
        await redis_client.setex(key, expire, value)

        # 5. 存成功了，给调用它的地方发个 True 报喜
        return True

    except Exception as e:
        # 6. 如果存的过程中出现了任何意外（比如 Redis 连不上）
        print(f"设置json缓存失败: {e}")
        # 7. 返回 False，告诉业务层没存进去
        return False