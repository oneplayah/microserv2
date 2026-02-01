from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
import os
from extensions import db



def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Конфигурация
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///auth.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'auth-secret-key')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 15 * 60
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = 24 * 60 * 60
    
    # Инициализация расширений
    db.init_app(app)
    JWTManager(app)
    
    # Регистрация Blueprints
    from routes.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    @app.route('/health')
    def health():
        return {"status": "ok", "service": "auth"}
    
    # Создание таблиц
    with app.app_context():
        db.create_all()
    

    return app

if __name__ == '__main__':
    app = create_app()
    print("🚀 Auth Service запущен на http://localhost:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)