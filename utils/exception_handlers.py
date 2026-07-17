from fastapi import FastAPI
from fastapi.exceptions import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from utils.exception import http_exception_handler,integrity_error_handler,sqlalchemy_error_handler,general_exception_handler

def register_exception_handlers(app: FastAPI):

    # ==========================================
    # 注册全局异常拦截器
    # ==========================================
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler) # 这个放最后作为兜底

 