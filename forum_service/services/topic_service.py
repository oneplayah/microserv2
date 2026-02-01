# from forum_service.models.topic import Topic
from app import db
from models.topic import Topic


def create_topic(title, content, author_id):
    topic = Topic(title=title, content=content, author_id=author_id)
    db.session.add(topic)
    db.session.commit()
    return topic

def get_all_topics():
    return Topic.query.order_by(Topic.created_at.desc()).all()

def get_topic_by_id(topic_id):
    return Topic.query.get(topic_id)