# from flask import Flask, request, jsonify
# import requests
# import time
# from flask_cors import CORS
# from routes import register_routes

# app = Flask(__name__)
# CORS(app)

# # Конфигурация сервисов
# SERVICES = {
#     'auth': 'http://auth-service:5001',
#     'forum': 'http://forum-service:5002'
# }

# @app.route('/auth/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
# def auth_proxy(path):
#     """Прокси для auth service"""
#     service_url = SERVICES['auth']
    
#     try:
#         # Подготавливаем запрос
#         method = request.method
#         headers = dict(request.headers)
#         # Удаляем заголовок Host
#         if 'Host' in headers:
#             del headers['Host']
        
#         # Формируем URL
#         url = f"{service_url}/auth/{path}"
        
#         # Отправляем запрос
#         response = requests.request(
#             method=method,
#             url=url,
#             headers=headers,
#             data=request.get_data(),
#             params=request.args.to_dict(),
#             timeout=30
#         )
        
#         # Возвращаем ответ
#         return response.content, response.status_code, response.headers.items()
    
#     except requests.exceptions.ConnectionError:
#         return jsonify({'error': 'Auth service is unavailable'}), 503
#     except Exception as e:
#         return jsonify({'error': f'Gateway error: {str(e)}'}), 500

# @app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
# def api_proxy(path):
#     """Прокси для forum service"""
#     service_url = SERVICES['forum']
    
#     try:
#         # Подготавливаем запрос
#         method = request.method
#         headers = dict(request.headers)
        
#         # Удаляем заголовок Host
#         if 'Host' in headers:
#             del headers['Host']
        
#         # Формируем URL
#         url = f"{service_url}/api/{path}"
        
#         # Отправляем запрос
#         response = requests.request(
#             method=method,
#             url=url,
#             headers=headers,
#             data=request.get_data(),
#             params=request.args.to_dict(),
#             timeout=30
#         )
        
#         # Возвращаем ответ
#         return response.content, response.status_code, response.headers.items()
    
#     except requests.exceptions.ConnectionError:
#         return jsonify({'error': 'Forum service is unavailable'}), 503
#     except Exception as e:
#         return jsonify({'error': f'Gateway error: {str(e)}'}), 500

# @app.route('/health')
# def health():
#     """Проверка здоровья gateway"""
#     return jsonify({
#         'status': 'ok',
#         'service': 'gateway',
#         'timestamp': time.time()
#     })

# @app.route('/')
# def index():
#     return jsonify({
#         'message': 'Forum API Gateway',
#         'endpoints': {
#             'auth': '/auth/*',
#             'api': '/api/*',
#             'health': '/health'
#         }
#     })

# if __name__ == '__main__':
#     register_routes(app)
#     print("🚀 Gateway запущен на http://localhost:5000")
#     print("🔧 Проксирует:")
#     print("   /auth/*  -> http://auth-service:5001")
#     print("   /api/*   -> http://forum-service:5002")
#     app.run(host='0.0.0.0', port=5000, debug=True)



from flask import Flask
from flask_cors import CORS
from routes import register_routes

app = Flask(__name__)
CORS(app)

if __name__ == '__main__':
    register_routes(app)
    print("🚀 Gateway запущен на http://localhost:5000")
    print("🔧 Проксирует:")
    print("   /auth/*  -> http://auth-service:5001")
    print("   /api/*   -> http://forum-service:5002")
    app.run(host='0.0.0.0', port=5000, debug=True)