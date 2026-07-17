from models.users import User
from starlette import status

from crud import users
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.sql import crud

from config.db_conf import get_db
from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse, UserUpdateRequest, UserChangePasswordRequest
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/user", tags=["users"])


@router.post("/register")
async def register(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
   #
   existing_user = await users.get_user_by_username(db, user_data.username)
   if existing_user:
       raise HTTPException(status_code=400,detail="User already exists")
   user=await users.create_user(db,user_data)
   token=await users.create_token(db,user.id)
   # return {
   #      "code": 200,
   #      "message": "注册成功",
   #      "data": {
   #          "token": token,
   #          "userInfo": {
   #              "id": user.id,
   #              "username": user.username,
   #              "bio": "这个人很懒，什么都没留下",
   #              "avatar": user.avatar,
   #          }
   #      }
   #  }
   response_data = UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
   return success_response(message="User created successfully",data=response_data)


@router.post("/login")
async def login(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
   #登录逻辑 ：验证用户是否存在
   user=await users.authenticate_user(db,user_data.username,user_data.password)
   if not user:
      raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Incorrect username or password")
   token = await users.create_token(db, user.id)
   response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
   return success_response(message="User logged in!!!",data=response_data)


@router.get("/info")
async def get_user_info(user: User=Depends(get_current_user)):
   return success_response(message="get User info successfully!",data=UserInfoResponse.model_validate(user))


@router.put("/update")
async def update_user_info(user_data: UserUpdateRequest,user: User=Depends(get_current_user),
                           db: AsyncSession=Depends(get_db)):
   user = await users.update_user(db,user.username,user_data)
   return success_response(message="User updated successfully",data=UserInfoResponse.model_validate(user))

@router.put("/password")
async def update_password(
        password_data: UserChangePasswordRequest,
        user: User= Depends(get_current_user),
         db: AsyncSession= Depends(get_db)):
   res_change_pwd= await users.change_password(db,user,password_data.old_password,password_data.new_password)
   # 【修复重点】旧密码验证失败，返回 400 错误，并给出明确的中文提示
   if not res_change_pwd:
      raise HTTPException(
         status_code=status.HTTP_400_BAD_REQUEST,
         detail="原密码错误，修改失败"
      )
   return success_response(message="修改密码成功")


