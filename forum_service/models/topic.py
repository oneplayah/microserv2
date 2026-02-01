from app import db
from models.user import User


class Topic(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, nullable=False)  # Только ID, без ForeignKey
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # Отношения без ForeignKey
    @property
    def author(self):
        # Можно реализовать вызов auth_service для получения данных пользователя
        # или просто вернуть минимальную информацию
        return {"id": self.author_id}