from flask import Blueprint, request, jsonify, session
from src.models.user import User, db
import secrets
import re

auth_bp = Blueprint('auth', __name__)

def is_valid_email(email):
    """التحقق من صحة البريد الإلكتروني"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/register', methods=['POST'])
def register():
    """تسجيل مستخدم جديد"""
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        required_fields = ['username', 'email', 'password', 'roblox_username', 'discord_username', 'age']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'حقل {field} مطلوب'}), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        roblox_username = data['roblox_username'].strip()
        discord_username = data['discord_username'].strip()
        age = int(data['age'])
        
        # التحقق من صحة البيانات
        if len(username) < 3:
            return jsonify({'error': 'اسم المستخدم يجب أن يكون 3 أحرف على الأقل'}), 400
        
        if not is_valid_email(email):
            return jsonify({'error': 'البريد الإلكتروني غير صحيح'}), 400
        
        if len(password) < 6:
            return jsonify({'error': 'كلمة المرور يجب أن تكون 6 أحرف على الأقل'}), 400
        
        if age < 13 or age > 100:
            return jsonify({'error': 'العمر يجب أن يكون بين 13 و 100 سنة'}), 400
        
        # التحقق من عدم وجود المستخدم مسبقاً
        if User.query.filter_by(username=username).first():
            return jsonify({'error': 'اسم المستخدم موجود مسبقاً'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'البريد الإلكتروني موجود مسبقاً'}), 400
        
        # إنشاء المستخدم الجديد
        user = User(
            username=username,
            email=email,
            roblox_username=roblox_username,
            discord_username=discord_username,
            age=age
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # تسجيل الدخول تلقائياً
        session['user_id'] = user.id
        session['username'] = user.username
        
        return jsonify({
            'message': 'تم إنشاء الحساب بنجاح',
            'user': user.to_dict()
        }), 201
        
    except ValueError:
        return jsonify({'error': 'العمر يجب أن يكون رقماً'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'حدث خطأ في إنشاء الحساب'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """تسجيل الدخول"""
    try:
        data = request.get_json()
        
        username_or_email = data.get('username_or_email', '').strip()
        password = data.get('password', '')
        
        if not username_or_email or not password:
            return jsonify({'error': 'اسم المستخدم/البريد الإلكتروني وكلمة المرور مطلوبان'}), 400
        
        # البحث عن المستخدم بالاسم أو البريد الإلكتروني
        user = User.query.filter(
            (User.username == username_or_email) | 
            (User.email == username_or_email.lower())
        ).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'اسم المستخدم أو كلمة المرور غير صحيحة'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'الحساب غير مفعل'}), 401
        
        # تسجيل الدخول
        session['user_id'] = user.id
        session['username'] = user.username
        
        return jsonify({
            'message': 'تم تسجيل الدخول بنجاح',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'حدث خطأ في تسجيل الدخول'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """تسجيل الخروج"""
    session.clear()
    return jsonify({'message': 'تم تسجيل الخروج بنجاح'}), 200

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """الحصول على بيانات المستخدم الحالي"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'غير مسجل الدخول'}), 401
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

@auth_bp.route('/check', methods=['GET'])
def check_auth():
    """التحقق من حالة تسجيل الدخول"""
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        if user and user.is_active:
            return jsonify({
                'authenticated': True,
                'user': user.to_dict()
            }), 200
    
    return jsonify({'authenticated': False}), 200

