from models.user import User, db
from flask_jwt_extended import create_access_token, create_refresh_token

def register_user(username, password):
    if User.query.filter_by(username=username).first():
        return None, "Пользователь уже существует"
    
    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user, "Регистрация успешна"

def login_user(username, password):
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return None, "Неверный логин или пароль"
    
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }, "Вход выполнен"