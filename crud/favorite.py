

from models.favorite import Favorite
from models.news import News
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

#检查收藏状态 当前用户 是否 收藏了这一条新闻
async def is_news_favorite(
        db:AsyncSession,
        user_id:int,
        news_id:int
):
    query = select(Favorite).where(Favorite.user_id == user_id, Favorite.news_id == news_id)
    result = await db.execute(query)
    #是否有收藏记录
    return result.scalar_one_or_none() is not None


# （截图上半部分，应该是判断是否已经收藏过的逻辑）
# return result.scalar_one_or_none() is not None

async def add_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    # 1. 在内存里新建一个“收藏”档案
    favorite = Favorite(user_id=user_id, news_id=news_id)

    # 2. 把这份新档案交给数据库管理员（排队等待）
    db.add(favorite)

    # 3. 管理员正式把档案写进硬盘（数据库）里
    await db.commit()

    # 4. 把刚刚存好的档案重新拿回来看一眼，获取数据库自动生成的字段（比如主键 ID、创建时间等）
    await db.refresh(favorite)

    # 5. 把完整的收藏记录返回给路由层
    return favorite


async def remove_news_favorite(
        db: AsyncSession,
        user_id: int,
        news_id: int
):
    stmt=delete(Favorite).where(Favorite.user_id == user_id,Favorite.news_id == news_id)
    # result 里面会包含这次操作的统计信息
    result = await db.execute(stmt)
    await db.commit()

    # 核心修复：直接通过 result.rowcount 获取被删除的行数
    # 如果大于 0，返回 True（取消收藏成功），否则返回 False
    return result.rowcount > 0


#获取列表
# 获取收藏列表：获取的是某个用户的收藏列表 + 分页功能
async def get_favorite_list(
        db: AsyncSession,
        user_id: int,
        page: int = 1,
        page_size: int = 10
):
    # 总量 + 收藏的新闻列表
    count_query = select(func.count()).where(Favorite.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    # 获取收藏列表 - 联表查询 join() + 收藏时间排序 + 分页
    # select(查询主体模型类, 字段别名).join(联合查询的模型类, 联合查询的条件).where().order_by().offset().limit()
    # 别名： Favorite.created_at.label("favorite_time")
    offset = (page - 1) * page_size
    # [
    # (新闻对象，收藏时间，收藏id)
    # ]
    query = (select(News, Favorite.created_at.label("favorite_time"), Favorite.id.label("favorite_id"))
             .join(Favorite, Favorite.news_id == News.id)
             .where(Favorite.user_id == user_id)
             .order_by(Favorite.created_at.desc())
             .offset(offset).limit(page_size)
             )
    result = await db.execute(query)
    rows= result.all()
    return rows,total

#清空收藏列表：当前用户的收藏列表
async def remove_all_favorite(
        db:AsyncSession,
        user_id: int
):
    # 是删除了几条数据（也就是数据库里受影响的行数）
    stmt=delete(Favorite).where(Favorite.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount or 0


