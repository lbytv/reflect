import os
import requests
import json
from datetime import datetime

class DiscordNotificationService:
    def __init__(self):
        self.webhook_url = os.getenv('DISCORD_WEBHOOK_URL', '')
        
    def send_application_notification(self, application_data):
        """إرسال إشعار تقديم جديد إلى الديسكورد"""
        if not self.webhook_url:
            print("تحذير: لم يتم تعيين Webhook URL للديسكورد")
            return False
            
        try:
            # إنشاء رسالة منسقة للديسكورد
            embed = {
                "title": "🆕 تقديم جديد - لوس سيتي",
                "description": f"تم استلام تقديم جديد للانضمام إلى **{self._get_department_name(application_data['department'])}**",
                "color": 0x7C3AED,  # اللون البنفسجي
                "fields": [
                    {
                        "name": "👤 اسم المستخدم في روبلوكس",
                        "value": application_data['roblox_username'],
                        "inline": True
                    },
                    {
                        "name": "💬 اسم المستخدم في ديسكورد", 
                        "value": application_data['discord_username'],
                        "inline": True
                    },
                    {
                        "name": "🎂 العمر",
                        "value": str(application_data['age']),
                        "inline": True
                    },
                    {
                        "name": "🎮 خبرة الرول بلاي",
                        "value": application_data['experience'][:500] + "..." if len(application_data['experience']) > 500 else application_data['experience'],
                        "inline": False
                    },
                    {
                        "name": "💭 سبب الرغبة في الانضمام",
                        "value": application_data['reason'][:500] + "..." if len(application_data['reason']) > 500 else application_data['reason'],
                        "inline": False
                    }
                ],
                "footer": {
                    "text": "لوس سيتي - نظام التقديمات",
                    "icon_url": "https://cdn.discordapp.com/emojis/123456789.png"  # يمكن إضافة أيقونة السيرفر هنا
                },
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # إضافة أزرار للموافقة والرفض (اختياري)
            message_data = {
                "embeds": [embed],
                "content": f"@here تقديم جديد يحتاج مراجعة! 🔔"
            }
            
            # إرسال الرسالة
            response = requests.post(
                self.webhook_url,
                json=message_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 204:
                print("تم إرسال إشعار الديسكورد بنجاح")
                return True
            else:
                print(f"فشل في إرسال إشعار الديسكورد: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"خطأ في إرسال إشعار الديسكورد: {str(e)}")
            return False
    
    def send_application_status_update(self, application_data, new_status, admin_notes=""):
        """إرسال إشعار تحديث حالة التقديم"""
        if not self.webhook_url:
            return False
            
        try:
            status_emoji = {
                'approved': '✅',
                'rejected': '❌',
                'pending': '⏳'
            }
            
            status_text = {
                'approved': 'تم قبول التقديم',
                'rejected': 'تم رفض التقديم', 
                'pending': 'التقديم قيد المراجعة'
            }
            
            color = {
                'approved': 0x10B981,  # أخضر
                'rejected': 0xEF4444,  # أحمر
                'pending': 0xF59E0B   # أصفر
            }
            
            embed = {
                "title": f"{status_emoji.get(new_status, '📝')} تحديث حالة التقديم",
                "description": f"**{status_text.get(new_status, 'تم تحديث التقديم')}**",
                "color": color.get(new_status, 0x7C3AED),
                "fields": [
                    {
                        "name": "👤 المتقدم",
                        "value": application_data['roblox_username'],
                        "inline": True
                    },
                    {
                        "name": "🏢 القسم",
                        "value": self._get_department_name(application_data['department']),
                        "inline": True
                    }
                ],
                "timestamp": datetime.utcnow().isoformat()
            }
            
            if admin_notes:
                embed["fields"].append({
                    "name": "📝 ملاحظات الإدارة",
                    "value": admin_notes,
                    "inline": False
                })
            
            message_data = {"embeds": [embed]}
            
            response = requests.post(
                self.webhook_url,
                json=message_data,
                headers={'Content-Type': 'application/json'}
            )
            
            return response.status_code == 204
            
        except Exception as e:
            print(f"خطأ في إرسال تحديث حالة التقديم: {str(e)}")
            return False
    
    def _get_department_name(self, department):
        """تحويل اسم القسم إلى العربية"""
        departments = {
            'police': 'الشرطة 👮‍♂️',
            'ambulance': 'الإسعاف 🚑',
            'fire': 'الإطفاء 🚒',
            'gang': 'العصابات 🔫',
            'civilian': 'الوظائف المدنية 👔'
        }
        return departments.get(department, department)
    
    def test_webhook(self):
        """اختبار الـ webhook"""
        if not self.webhook_url:
            return False, "لم يتم تعيين Webhook URL"
            
        try:
            test_message = {
                "embeds": [{
                    "title": "🧪 اختبار الاتصال",
                    "description": "تم ربط نظام التقديمات بالديسكورد بنجاح!",
                    "color": 0x7C3AED,
                    "footer": {
                        "text": "لوس سيتي - نظام التقديمات"
                    },
                    "timestamp": datetime.utcnow().isoformat()
                }]
            }
            
            response = requests.post(
                self.webhook_url,
                json=test_message,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 204:
                return True, "تم الاختبار بنجاح"
            else:
                return False, f"فشل الاختبار: {response.status_code}"
                
        except Exception as e:
            return False, f"خطأ في الاختبار: {str(e)}"

