from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    roblox_username = db.Column(db.String(80), nullable=True)
    discord_username = db.Column(db.String(80), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # علاقة مع التقديمات
    applications = db.relationship('Application', backref='user', lazy=True)
    
    def set_password(self, password):
        """تشفير كلمة المرور"""
        self.password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    def check_password(self, password):
        """التحقق من كلمة المرور"""
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'roblox_username': self.roblox_username,
            'discord_username': self.discord_username,
            'age': self.age,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }

