from flask import Blueprint, request, jsonify
import requests
import os
#from forum_service.services.topic_service import create_topic, get_all_topics, get_topic_by_id
from services.topic_service import create_topic, get_all_topics, get_topic_by_id
topics_bp = Blueprint('topics', __name__)

def verify_token(token):
    """Верификация токена через auth_service"""
    auth_service_url = os.getenv('AUTH_SERVICE_URL', 'http://localhost:5001')  # Убедись, что здесь localhost
    try:
        response = requests.post(
            f"{auth_service_url}/auth/verify",
            headers={'Authorization': f'Bearer {token}'},
            timeout=5
        )
        print(f"[DEBUG] Auth service response status: {response.status_code}")
        print(f"[DEBUG] Auth service response body: {response.text}")  # ← Очень важно!
        
        if response.status_code == 200:
            try:
                data = response.json()
                return True, data
            except json.JSONDecodeError:
                print("[DEBUG] Failed to decode JSON from auth service")
                return False, None
        else:
            print(f"[DEBUG] Auth service returned {response.status_code}")
            return False, None
    except requests.exceptions.ConnectionError:
        print("[DEBUG] Connection refused to auth service")
        return False, None
    except requests.exceptions.Timeout:
        print("[DEBUG] Timeout connecting to auth service")
        return False, None
    except Exception as e:
        print(f"[DEBUG] Unexpected error: {e}")
        return False, None


@topics_bp.route('/topics', methods=['GET'])
def get_topics():
    topics = get_all_topics()
    return jsonify([{
        "id": t.id,
        "title": t.title,
        "content": t.content,
        "author": t.author,
        "created_at": t.created_at.isoformat() if t.created_at else None
    } for t in topics])

@topics_bp.route('/topics', methods=['POST'])
def create_new_topic():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"msg": "Требуется авторизация"}), 401
    
    token = auth_header.split(' ')[1]
    is_valid, user_data = verify_token(token)
    
    if not is_valid:
        return jsonify({"msg": "Invalid token"}), 401
    
    data = request.json
    title = data.get('title')
    content = data.get('content')
    
    if not title or not content:
        return jsonify({"msg": "Требуются заголовок и содержание"}), 400
    
    topic = create_topic(title, content, user_data['user_id'])
    return jsonify({
        "id": topic.id,
        "title": topic.title,
        "content": topic.content,
        "author": topic.author,
        "created_at": topic.created_at.isoformat() if topic.created_at else None
    }), 201