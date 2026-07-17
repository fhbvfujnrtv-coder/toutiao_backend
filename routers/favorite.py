from sys import prefix

from starlette import status

from config.db_conf import get_db
from crud import favorite
from fastapi import APIRouter, Depends, HTTPException
from fastapi.params import Query
from models.users import User
from routers import news
from schemas.favorite import FavoriteCheckResponse, FavoriteAddRequest, FavoriteListResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.functions import user
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/favorite",tags=["favorite"])

@router.get("/check")
async def check_favorite(
    news_id: int = Query(...,alias="newsId"),
    user: User= Depends(get_current_user),
    db: AsyncSession= Depends(get_db)
):
    is_favorited=await favorite.is_news_favorite(db,user.id,news_id)
    return success_response(message="检查收藏状态成功",data=FavoriteCheckResponse(isFavorited=is_favorited))

@router.post("/add")
async def add_favorite(
        data: FavoriteAddRequest,
        user: User = Depends(get_current_user),
        db: AsyncSession= Depends(get_db)
):
    # 👇 调用你刚刚截图中那个“干活”的函数
    result =await favorite.add_news_favorite(
        db=db,
        user_id=user.id,  # 从保安那里拿到的真实用户 ID
        news_id=data.news_id  # 从前端传过来的表单里拿到的新闻 ID
    )
    return success_response(message="添加收藏成功",data=result)

@router.delete("/remove")
async def remove_favorite(
        news_id: int = Query(...,alias="newsId"),
        user: User = Depends(get_current_user),
        db: AsyncSession= Depends(get_db)
):
    result =await favorite.remove_news_favorite(db,user.id,news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="收藏记录不存在")
    return success_response(message="删除收藏成功")



# 假设这些是你项目中已经导入的模块
# from config.db_conf import get_db
# from utils.auth import get_current_user
# from utils.response import success_response

# from crud import favorite

@router.get("/list")
async def get_favorite_list(
        page: int = Query(1, ge=1),
# $$\text{pageSize} \in [1, 100]$$
        page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
):
    # 1. 联表查询，拿到当前页面的收藏数据列表(rows)以及该用户的收藏总数(total)
    rows, total = await favorite.get_favorite_list(db, user.id, page, page_size)

    # 2. 列表推导式：把 SQLAlchemy 查出来的元组列表，转换为前端好解析的字典列表
    favorite_list = [{
        **news.__dict__,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    } for news, favorite_time, favorite_id in rows]

    # 3. 算一算后面还有没有数据，用于前端决定是否继续“上拉加载更多”
    has_more = total > page * page_size

    # 4. 把刚才准备好的数据，塞进 Pydantic 定义的响应模型中打包
    data = FavoriteListResponse(list=favorite_list, total=total, hasMore=has_more)

    # 5. 格式化返回：带上状态码、成功文案，并将打包好的数据作为 data 节点返回给前端
    return success_response(message="获取收藏列表成功", data=data)


@router.delete("/clear")
async def clear_favorite(
        user:User=Depends(get_current_user),
        db: AsyncSession= Depends(get_db)
):
    count=await favorite.remove_all_favorite(db,user.id)
    return success_response(message=f"清空{count}条记录")



