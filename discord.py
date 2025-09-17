from flask import Blueprint, request, jsonify
from src.services.discord_service import DiscordNotificationService
from flask_cors import cross_origin
import logging

discord_bp = Blueprint('discord', __name__)
logger = logging.getLogger(__name__)

@discord_bp.route('/discord/test', methods=['POST'])
@cross_origin()
def test_discord_webhook():
    """Test Discord webhook connection"""
    try:
        discord_service = DiscordNotificationService()
        success, message = discord_service.test_webhook()
        
        if success:
            return jsonify({
                'status': 'success',
                'message': message
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': message
            }), 400
            
    except Exception as e:
        logger.error(f"Error testing Discord webhook: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'خطأ في الاختبار: {str(e)}'
        }), 500

@discord_bp.route('/discord/webhook', methods=['POST'])
@cross_origin()
def update_webhook_url():
    """Update Discord webhook URL"""
    try:
        data = request.get_json()
        webhook_url = data.get('webhook_url')
        
        if not webhook_url:
            return jsonify({'error': 'Webhook URL is required'}), 400
        
        # Update environment variable (for current session)
        import os
        os.environ['DISCORD_WEBHOOK_URL'] = webhook_url
        
        # Test the new webhook
        discord_service = DiscordNotificationService()
        success, message = discord_service.test_webhook()
        
        if success:
            return jsonify({
                'status': 'success',
                'message': 'تم تحديث Webhook بنجاح وتم اختباره'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': f'تم التحديث لكن فشل الاختبار: {message}'
            }), 400
            
    except Exception as e:
        logger.error(f"Error updating webhook: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'خطأ في التحديث: {str(e)}'
        }), 500

