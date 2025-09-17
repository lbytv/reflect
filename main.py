import os
import sys
# DON'T CHANGE THIS LINE
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, session
from flask_cors import CORS
from src.models.user import db
from src.routes.auth import auth_bp
from src.routes.application import application_bp
from src.routes.discord import discord_bp

def create_app():
    app = Flask(__name__)
    
    # إعدادات التطبيق
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'loscity_secret_key_2025')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///loscity.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # تمكين CORS
    CORS(app, supports_credentials=True, origins=['*'])
    
    # تهيئة قاعدة البيانات
    db.init_app(app)
    
    # تسجيل البلوبرينتس
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(application_bp, url_prefix='/api')
    app.register_blueprint(discord_bp, url_prefix='/api/discord')
    
    # إنشاء الجداول
    with app.app_context():
        db.create_all()
    
    @app.route('/api/health')
    def health_check():
        return {'status': 'healthy', 'service': 'لوس سيتي API'}, 200
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)

