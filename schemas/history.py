from datetime import datetime

from pydantic import BaseModel, Field

from pydantic.v1 import ConfigDict
from schemas.base import NewsItemBase


class HistoryCheckResponse(BaseModel):
    is_Historyd: bool =Field(..., alias="isHistoryd")

class HistoryAddRequest(BaseModel):
    news_id: int=Field(..., alias="newsId")

#规划两个类 新闻模型类 收藏类
class HistoryNewsItemResponse(NewsItemBase):
    History_id: int = Field(..., alias="HistoryId")
    History_time: datetime = Field(..., alias="HistoryTime")

# 收藏列表接口响应模型类
class HistoryListResponse(BaseModel):
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")



#收藏列表接口响应模型类
class HistoryDeleteRequest(BaseModel):
    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool =Field(..., alias="hasMore")

    model_config = ConfigDict(
        populate_default=True,
        from_attributes=True
    )
