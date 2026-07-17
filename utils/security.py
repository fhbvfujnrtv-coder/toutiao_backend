from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

# 初始化密码哈希对象 (这是 pwdlib 的现代用法)
password_hash = PasswordHash((BcryptHasher(),))

# 加密 (带上防止 72 字节报错的截断保护)
def get_password_hash(password: str) -> str:
    safe_password = password[:72]
    return password_hash.hash(safe_password)

# 密码校验 (同样需要截断保护)
def verify_password(plain_password: str, hashed_password: str) -> bool:
    safe_password = plain_password[:72]
    return password_hash.verify(safe_password, hashed_password)