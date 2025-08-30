from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from data_base import User, get_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Auth:

    @staticmethod
    def verify_password(plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def password_hash(password):
        return pwd_context.hash(password)

    @staticmethod
    def authenticate_user(db, username, password):
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return False
        if not Auth.verify_password(password, user.password):
            return False
        return user

security = HTTPBasic() # протокол передачи данный

def get_current_user(
        credentials: HTTPBasicCredentials = Depends(security), # Depends вносит функцию внуторь функции
        db: Session = Depends(get_db) # передаем сесию
):
    # получаем пользовотеля
    # credentials - строка запроса из которой достаем мы username password
    user = Auth.authenticate_user(db, credentials.username, credentials.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Неверные учетные данные пользователя"
        )
    return user