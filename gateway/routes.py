from flask import request, jsonify, make_response
import requests
import time
import json

# Конфигурация сервисов
SERVICES = {
    'auth': 'http://auth-service:5001',
    'forum': 'http://forum-service:5002'
}

def forward_request(service_name, path):
    """Перенаправление запроса на соответствующий сервис"""
    service_url = SERVICES.get(service_name)
    
    if not service_url:
        return jsonify({'error': 'Service not found'}), 404
    
    try:
        # Подготавливаем запрос
        method = request.method
        headers = dict(request.headers)
        
        # Удаляем заголовок Host, чтобы не мешать
        if 'Host' in headers:
            del headers['Host']
        
        # Подготавливаем данные
        data = None
        if request.data:
            data = request.data
        
        params = request.args.to_dict()
        
        # Формируем URL
        url = f"{service_url}{path}"
        print(f"[Gateway] Forwarding {method} {request.path} -> {url}")
        
        # Отправляем запрос
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            data=data,
            params=params,
            cookies=request.cookies,
            timeout=30,
            allow_redirects=False
        )
        
        # Формируем ответ
        response_data = response.content
        status_code = response.status_code
        response_headers = [(key, value) for key, value in response.headers.items()]
        
        print(f"[Gateway] Response from {service_name}: {status_code}")
        
        return response_data, status_code, response_headers
    
    except requests.exceptions.ConnectionError:
        print(f"[Gateway] Connection error to {service_name} service")
        return jsonify({'error': f'{service_name.capitalize()} service is unavailable'}), 503
    except requests.exceptions.Timeout:
        print(f"[Gateway] Timeout connecting to {service_name} service")
        return jsonify({'error': f'{service_name.capitalize()} service timeout'}), 504
    except Exception as e:
        print(f"[Gateway] Error: {str(e)}")
        return jsonify({'error': f'Gateway error: {str(e)}'}), 500

def register_routes(app):
    """Регистрация всех маршрутов в приложении"""
    
    @app.route('/auth/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
    def auth_proxy(path):
        """Прокси для auth service"""
        return forward_request('auth', f'/auth/{path}')
    
    @app.route('/api/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
    def api_proxy(path):
        """Прокси для forum service"""
        return forward_request('forum', f'/api/{path}')
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Проверка здоровья gateway"""
        return jsonify({
            'status': 'ok',
            'service': 'gateway',
            'timestamp': time.time()
        })
    
    @app.route('/services/status', methods=['GET'])
    def services_status():
        """Проверка статуса всех сервисов"""
        status = {}
        
        for service_name, service_url in SERVICES.items():
            try:
                response = requests.get(f"{service_url}/health", timeout=2)
                status[service_name] = {
                    'status': 'up' if response.status_code == 200 else 'down',
                    'response_time': response.elapsed.total_seconds(),
                    'url': service_url
                }
            except requests.exceptions.RequestException:
                status[service_name] = {
                    'status': 'down',
                    'response_time': None,
                    'url': service_url
                }
        
        return jsonify({
            'gateway': 'up',
            'services': status,
            'timestamp': time.time()
        })
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Route not found'}), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({'error': 'Method not allowed'}), 405