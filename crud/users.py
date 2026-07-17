
import uuid
from datetime import datetime, timedelta
from idlelib import query

from fastapi import HTTPException
from schemas.users import UserRequest, UserUpdateRequest
from sqlalchemy import select, update

from models.users import User, UserToken
from sqlalchemy.ext.asyncio import AsyncSession
from utils import security


#根据用户名查询数据库
async def get_user_by_username(session: AsyncSession, username: str):
    query=select(User).where(User.username == username)
    result=await session.execute(query)
    return result.scalar_one_or_none()

#创建用户
async def create_user(db: AsyncSession,user_data:UserRequest):
    #先密码加密处理
    hashed_password=security.get_password_hash(user_data.password)
    user=User(username=user_data.username,password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

#生成token
async def create_token(db:AsyncSession,user_id: int):
    #生成token+设置过期时间-》查询数据库当前用户token-》有：更新：没有：添加
    token=str(uuid.uuid4())
    expires_at= datetime.now() + timedelta(days=7)
    query=select(UserToken).where(UserToken.user_id==user_id)
    result=await db.execute(query)
    user_token=result.scalar_one_or_none()

    if user_token:
        user_token.token=token
        user_token.expires_at=expires_at
    else:
        user_token=UserToken(user_id=user_id,token=token,expires_at=expires_at)
        db.add(user_token)
        await db.commit()
    return token

#登录 验证密码
async def authenticate_user(db: AsyncSession,username: str,password: str):
     user= await get_user_by_username(db,username)
     if not user:
         return None
     if not security.verify_password(password,user.password):
         return None

     return user


#根据token查用户：验证token-》查询用户
async def get_user_by_token(db: AsyncSession,token: str):
    query=select(UserToken).where(UserToken.token==token)
    result=await db.execute(query)
    db_token=result.scalar_one_or_none()

    if not db_token or db_token.expires_at < datetime.now():
        return None

    query=select(User).where(User.id == db_token.user_id)
    result=await db.execute(query)
    return result.scalar_one_or_none()

# 更新用户信息：update更新 -> 检查是否命中 -> 获取更新后的用户返回
async def update_user(db: AsyncSession, username: str, user_data: UserUpdateRequest):
    # update(User).where(User.username == username).values(字段=值, 字段=值)
    # user_data 是一个Pydantic类型，得到字典 -> ** 解包
    # 没有设置值的不更新
    query = update(User).where(User.username == username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none=True
    ))
    result = await db.execute(query)
    await db.commit()

    # 检查更新
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 获取一下更新后的用户
    updated_user = await get_user_by_username(db, username)
    return updated_user

#修改密码
async def change_password(db: AsyncSession, user:User,old_password: str, new_password: str):
    # 【修复重点】拿输入的旧密码，去对比数据库里存的哈希密码 (user.password)
    if not security.verify_password(old_password, user.password):
        return False
    hashed_new_pwd = security.get_password_hash(new_password)
    user.password = hashed_new_pwd
    # 更新：由sql  真正接管这个User 对象 确保可以commit
    # 规避 session  过期或关闭导致不能提交的问题
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True