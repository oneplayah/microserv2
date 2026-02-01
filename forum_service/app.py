from flask import Flask
from extensions import db
from flask_cors import CORS
import os


def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Конфигурация
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///forum.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Инициализация расширений
    db.init_app(app)
    
    # Регистрация Blueprints
    from routes.topics import topics_bp
    from routes.comments import comments_bp
    
    app.register_blueprint(topics_bp, url_prefix='/api')
    app.register_blueprint(comments_bp, url_prefix='/api')
    
    @app.route('/health')
    def health():
        return {"status": "ok", "service": "forum"}
    
    # Создание таблиц
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    print("🚀 Forum Service запущен на http://localhost:5002")
    app.run(host='0.0.0.0', port=5002, debug=True)