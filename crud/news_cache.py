

from cache.news_cache import get_cached_categories, set_cache_categories, get_cache_news_list, set_cache_news_list
from fastapi.encoders import jsonable_encoder
from schemas.base import NewsItemBase
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from models.news import Category, News


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):
    #先尝试从缓存中获取数据
    cached_ccategories=await get_cached_categories()
    if cached_ccategories:
        return cached_ccategories



    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    # return result.scalars().all()
    categories=result.scalars().all()
    #写入缓存

    if categories:
         categories=jsonable_encoder(categories)
         await set_cache_categories(categories)


    #返回数据
    return categories


async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    #先尝试从缓存中获取新闻列表
    # 假设每页展示10条数据(limit=10)：
    #
    # 第1页：不跳过数据。skip = (1 - 1) * 10 = 0
    #
    # 第2页：跳过前面10 条。skip = (2 - 1) * 10 = 10
    #
    # 第3页：跳过前面20条。skip = (3 - 1) * 10 = 20
    #
    # 总结出公式：skip = (page - 1) * limit
    # // (整除)：算除法，但只保留商的整数部分。比如10 // 3
    # 结果是 3；20 // 10结果是2。
    page=skip//limit+1
    cached_list =await get_cache_news_list(category_id,page,limit)
    if cached_list:
        return [News(**item) for item in cached_list]
    # News(**item)的作用是：把一个普通的Python 字典（Dict），一键“组装”成一个
    # SQLAlchemy的ORM模型对象（Object）。


    # 查询的是指定分类下的所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list= result.scalars().all()

    #写入缓存
    if news_list:
        #先把orm数据转换成字典才能写入缓存
        #orm转成pydanic再转成zidian
        #by_alias=false 不适用别名
        news_data = [NewsItemBase.model_validate(item).model_dump(mode="json", by_alias=False) for item in news_list]
        await set_cache_news_list(category_id,page,limit,news_data)

    return news_list



async def get_news_count(db: AsyncSession, category_id: int):
    # 查询的是指定分类下的新闻数量
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()  # 只能有一个结果，否则报错


async def get_news_detail(db: AsyncSession, news_id: int):
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def increase_news_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    # 更新 → 检查数据库是否真的命中了数据 → 命中了返回True
    return result.rowcount > 0


async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):
    # order_by 排序 → 浏览量和发布时间
    stmt = select(News).where(
        News.category_id == category_id,
        News.id != news_id
    ).order_by(
        News.views.desc(),  # 默认是升序，desc 表示降序
        News.publish_time.desc()
    ).limit(limit)
    result = await db.execute(stmt)
    # return result.scalars().all()
    related_news = result.scalars().all()
    # 列表推导式 推导出新闻的核心数据，然后再 return
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views
    } for news_detail in related_news]
