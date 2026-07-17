from datetime import datetime

from pydantic import BaseModel, Field

from pydantic.v1 import ConfigDict
from schemas.base import NewsItemBase


class FavoriteCheckResponse(BaseModel):
    is_favorited: bool =Field(..., alias="isFavorited")

class FavoriteAddRequest(BaseModel):
    news_id: int=Field(..., alias="newsId")

#规划两个类 新闻模型类 收藏类
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(..., alias="favoriteId")
    favorite_time: datetime = Field(..., alias="favoriteTime")

# 收藏列表接口响应模型类
class FavoriteListResponse(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")



#收藏列表接口响应模型类
class FavoriteDeleteRequest(BaseModel):
    list: list[FavoriteNewsItemResponse]
    total: int
    has_more: bool =Field(..., alias="hasMore")

    model_config = ConfigDict(
        populate_default=True,
        from_attributes=True
    )
