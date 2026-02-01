from flask import Blueprint, request, jsonify
import requests
import os
# from forum_service.services.comment_service import (
#     add_comment, 
#     get_comments_by_topic, 
#     get_comment_by_id,
#     delete_comment
# )
from services.comment_service import add_comment, get_comments_by_topic, get_comment_by_id, delete_comment


comments_bp = Blueprint('comments', __name__)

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


def get_user_id_from_token():
    """Извлечение user_id из токена"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header.split(' ')[1]
    is_valid, user_data = verify_token(token)
    
    if not is_valid:
        return None
    
    return user_data.get('user_id')

@comments_bp.route('/topics/<int:topic_id>/comments', methods=['GET'])
def get_comments(topic_id):
    """Получение всех комментариев топика"""
    comments = get_comments_by_topic(topic_id)
    return jsonify([{
        "id": c.id,
        "content": c.content,
        "author": c.author,
        "topic_id": c.topic_id,
        "created_at": c.created_at.isoformat() if c.created_at else None
    } for c in comments])

@comments_bp.route('/topics/<int:topic_id>/comments', methods=['POST'])
def post_comment(topic_id):
    """Создание нового комментария"""
    # Проверка авторизации
    current_user_id = get_user_id_from_token()
    if not current_user_id:
        return jsonify({"msg": "Требуется авторизация"}), 401
    
    data = request.json
    if not data:
        return jsonify({"msg": "Отсутствуют данные"}), 400
    
    content = data.get('content')
    if not content or not content.strip():
        return jsonify({"msg": "Комментарий не может быть пустым"}), 400
    
    # Создание комментария
    try:
        comment = add_comment(content.strip(), current_user_id, topic_id)
        return jsonify({
            "id": comment.id,
            "content": comment.content,
            "author": comment.author,
            "topic_id": comment.topic_id,
            "created_at": comment.created_at.isoformat() if comment.created_at else None
        }), 201
    except Exception as e:
        return jsonify({"msg": f"Ошибка при создании комментария: {str(e)}"}), 500

@comments_bp.route('/topics/<int:topic_id>/comments/<int:comment_id>', methods=['GET'])
def get_comment(topic_id, comment_id):
    """Получение конкретного комментария"""
    comment = get_comment_by_id(comment_id)
    if not comment or comment.topic_id != topic_id:
        return jsonify({"msg": "Комментарий не найден"}), 404
    
    return jsonify({
        "id": comment.id,
        "content": comment.content,
        "author": comment.author,
        "topic_id": comment.topic_id,
        "created_at": comment.created_at.isoformat() if comment.created_at else None
    })

@comments_bp.route('/topics/<int:topic_id>/comments/<int:comment_id>', methods=['DELETE'])
def delete_specific_comment(topic_id, comment_id):
    """Удаление комментария"""
    # Проверка авторизации
    current_user_id = get_user_id_from_token()
    if not current_user_id:
        return jsonify({"msg": "Требуется авторизация"}), 401
    
    # Проверка существования комментария
    comment = get_comment_by_id(comment_id)
    if not comment or comment.topic_id != topic_id:
        return jsonify({"msg": "Комментарий не найден"}), 404
    
    # Удаление с проверкой прав
    comment, msg = delete_comment(comment_id, current_user_id)
    if comment:
        return jsonify({"msg": msg}), 200
    else:
        return jsonify({"msg": msg}), 403

@comments_bp.route('/topics/<int:topic_id>/comments/<int:comment_id>', methods=['PUT'])
def update_comment(topic_id, comment_id):
    """Обновление комментария"""
    # Проверка авторизации
    current_user_id = get_user_id_from_token()
    if not current_user_id:
        return jsonify({"msg": "Требуется авторизация"}), 401
    
    # Проверка существования комментария
    comment = get_comment_by_id(comment_id)
    if not comment or comment.topic_id != topic_id:
        return jsonify({"msg": "Комментарий не найден"}), 404
    
    # Проверка авторства
    if comment.author_id != current_user_id:
        return jsonify({"msg": "Нет прав на редактирование"}), 403
    
    data = request.json
    if not data:
        return jsonify({"msg": "Отсутствуют данные"}), 400
    
    content = data.get('content')
    if not content or not content.strip():
        return jsonify({"msg": "Комментарий не может быть пустым"}), 400
    
    # Обновление комментария
    try:
        comment.content = content.strip()
        from app import db
        db.session.commit()
        
        return jsonify({
            "id": comment.id,
            "content": comment.content,
            "author": comment.author,
            "topic_id": comment.topic_id,
            "created_at": comment.created_at.isoformat() if comment.created_at else None
        }), 200
    except Exception as e:
        return jsonify({"msg": f"Ошибка при обновлении комментария: {str(e)}"}), 500