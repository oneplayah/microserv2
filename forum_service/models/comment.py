from app import db
from datetime import datetime

class Comment(db.Model):
    __tablename__ = 'comment'
    
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, nullable=False)
    topic_id = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Comment {self.id} by {self.author_id}>'
    
    @property
    def author(self):
        """Возвращает информацию об авторе"""
        # Здесь можно сделать запрос к auth_service для получения данных пользователя
        # Или вернуть базовую информацию
        return {
            "id": self.author_id,
            "username": f"user_{self.author_id}"  # Заглушка
        }
    
    def to_dict(self):
        """Преобразование в словарь"""
        return {
            "id": self.id,
            "content": self.content,
            "author": self.author,
            "topic_id": self.topic_id,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }