from app import db
from models.comment import Comment


def add_comment(content, author_id, topic_id):
    comment = Comment(
        content=content, 
        author_id=author_id, 
        topic_id=topic_id
    )
    db.session.add(comment)
    db.session.commit()
    return comment

def get_comments_by_topic(topic_id):
    return Comment.query.filter_by(topic_id=topic_id)\
                       .order_by(Comment.created_at.asc())\
                       .all()

def get_comment_by_id(comment_id):
    return Comment.query.get(comment_id)

def delete_comment(comment_id, user_id):
    """Удаление комментария с проверкой авторства"""
    comment = Comment.query.get(comment_id)
    if not comment:
        return None, "Комментарий не найден"
    
    if comment.author_id != user_id:
        return None, "Нет прав на удаление"
    
    db.session.delete(comment)
    db.session.commit()
    return comment, "Комментарий удален"