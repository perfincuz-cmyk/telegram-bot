import telebot
import requests
from telebot import types
import logging
import time
import os
import json
from datetime import datetime
import hashlib
import sqlite3

# Logging ni sozlash
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot tokeni
BOT_TOKEN = "8425128785:AAFJy9p5upMJ6kNM-dG402aDofyjD8pBPVA"
bot = telebot.TeleBot(BOT_TOKEN)

# ==================== AZURE AI CONFIG ====================
AZURE_OPENAI_ENDPOINT = "https://XXXX.openai.azure.com/"
AZURE_OPENAI_KEY = "XXXX"
AZURE_OPENAI_DEPLOYMENT = "angren-ai-check"
AZURE_OPENAI_API_VERSION = "2024-02-15-preview"

def ai_check_with_azure(text):
    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_OPENAI_KEY
    }

    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "Siz Angren Erkin Iqtisodiy Zona Direksiyasi uchun "
                    "investitsiya loyihalarini baholovchi AI ekspertsiz. "
                    "Loyihaning mosligi haqida aniq xulosa bering."
                )
            },
            {
                "role": "user",
                "content": text
            }
        ],
        "temperature": 0.2
    }

    url = (
        f"{AZURE_OPENAI_ENDPOINT}openai/deployments/"
        f"{AZURE_OPENAI_DEPLOYMENT}/chat/completions"
        f"?api-version={AZURE_OPENAI_API_VERSION}"
    )

    response = requests.post(url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"]

# ==================== ADMIN KONFIGURATSIYASI ====================
ADMIN_ID = 1465081866
ADMIN_IDS = [ADMIN_ID]

# ==================== BAZA SOZLAMALARI ====================
DOCUMENTS_DIR = "documents"
os.makedirs(DOCUMENTS_DIR, exist_ok=True)
DOCUMENTS_DB = "documents_db.json"

LAND_AREAS_DIR = "land_areas"
os.makedirs(LAND_AREAS_DIR, exist_ok=True)

DB_NAME = "angren_eiz.db"

# ==================== TILLAR ====================
LANGUAGES = {
    'uz': "🇺🇿 O'zbek",
    'ru': "🇷🇺 Русский",
    'en': "🇬🇧 English",
    'zh': "🇨🇳 中文"
}

# ==================== MATNLAR ====================
TEXTS = {
    'welcome': {
        'uz': "🏭 *Angren EIZ Rasmiy Botiga xush kelibsiz!*",
        'ru': "🏭 *Добро пожаловать в официальный бот Angren EIZ!*",
        'en': "🏭 *Welcome to Angren EIZ Official Bot!*",
        'zh': "🏭 *欢迎来到安格伦经济特区官方机器人!*"
    },
    'select_language': {
        'uz': "🌐 *Iltimos, tilni tanlang:*",
        'ru': "🌐 *Пожалуйста, выберите язык:*",
        'en': "🌐 *Please select language:*",
        'zh': "🌐 *请选择语言:*"
    },
    'menu_lots': {
        'uz': "📋 Bo'sh yer maydonlari",
        'ru': "📋 Свободные земельные участки",
        'en': "📋 Vacant land areas",
        'zh': "📋 空地面积"
    },
    'menu_info': {
        'uz': "ℹ️ Ma'lumot",
        'ru': "ℹ️ Информация",
        'en': "ℹ️ Information",
        'zh': "ℹ️ 信息"
    },
    'menu_contact': {
        'uz': "☎️ Aloqa",
        'ru': "☎️ Контакты",
        'en': "☎️ Contact",
        'zh': "☎️ 联系"
    },
    'menu_ai': {
        'uz': "🤖 AI Maslahatchi",
        'ru': "🤖 AI Помощник",
        'en': "🤖 AI Assistant",
        'zh': "🤖 人工智能助手"
    },
    'menu_language': {
        'uz': "🌐 Tilni o'zgartirish",
        'ru': "🌐 Сменить язык",
        'en': "🌐 Change language",
        'zh': "🌐 更改语言"
    },
    'menu_documents': {
        'uz': "📁 Hujjatlar",
        'ru': "📁 Документы",
        'en': "📁 Documents",
        'zh': "📁 文件"
    },
    'menu_investment': {
        'uz': "💰 Investitsiya va biznes",
        'ru': "💰 Инвестиции и бизнес",
        'en': "💰 Investment and business",
        'zh': "💰 投资与商业"
    },
    'menu_benefits': {
        'uz': "🏆 Imtiyozlar",
        'ru': "🏆 Льготы",
        'en': "🏆 Benefits",
        'zh': "🏆 优惠政策"
    },
    'menu_utility_prices': {
        'uz': "⚡ Kommunal to'lov narxlari",
        'ru': "⚡ Цены на коммунальные услуги",
        'en': "⚡ Utility prices",
        'zh': "⚡ 公用事业价格"
    },
    'menu_infrastructure': {
        'uz': "🏗️ Infratuzilma",
        'ru': "🏗️ Инфраструктура",
        'en': "🏗️ Infrastructure",
        'zh': "🏗️ 基础设施"
    },
    'menu_tasks': {
        'uz': "📋 Vazifalar",
        'ru': "📋 Задачи",
        'en': "📋 Tasks",
        'zh': "📋 任务"
    },
    'doc_upload': {
        'uz': "📤 Hujjat yuklash (Admin)",
        'ru': "📤 Загрузить документ (Админ)",
        'en': "📤 Upload document (Admin)",
        'zh': "📤 上传文件 (管理员)"
    },
    'doc_list': {
        'uz': "📋 Hujjatlar ro'yxati",
        'ru': "📋 Список документов",
        'en': "📋 Documents list",
        'zh': "📋 文件列表"
    },
    'delete_doc': {
        'uz': "🗑️ Hujjatni o'chirish",
        'ru': "🗑️ Удалить документ",
        'en': "🗑️ Delete document",
        'zh': "🗑️ 删除文件"
    },
    'upload_success': {
        'uz': "✅ Hujjat muvaffaqiyatli yuklandi!",
        'ru': "✅ Документ успешно загружен!",
        'en': "✅ Document uploaded successfully!",
        'zh': "✅ 文件上传成功!"
    },
    'upload_error': {
        'uz': "❌ Hujjat yuklashda xatolik",
        'ru': "❌ Ошибка при загрузке документа",
        'en': "❌ Error uploading document",
        'zh': "❌ 文件上传错误"
    },
    'no_docs': {
        'uz': "📭 Hali hech qanday hujjat yuklanmagan",
        'ru': "📭 Документы еще не загружены",
        'en': "📭 No documents uploaded yet",
        'zh': "📭 尚未上传任何文件"
    },
    'select_doc_type': {
        'uz': "📄 Hujjat turini tanlang:",
        'ru': "📄 Выберите тип документа:",
        'en': "📄 Select document type:",
        'zh': "📄 选择文件类型:"
    },
    'enter_doc_name': {
        'uz': "📝 Hujjat nomini kiriting:",
        'ru': "📝 Введите название документа:",
        'en': "📝 Enter document name:",
        'zh': "📝 输入文件名称:"
    },
    'enter_doc_desc': {
        'uz': "📝 Hujjat tavsifini kiriting:",
        'ru': "📝 Введите описание документа:",
        'en': "📝 Enter document description:",
        'zh': "📝 输入文件描述:"
    },
    'cancel_upload': {
        'uz': "❌ Yuklashni bekor qilish",
        'ru': "❌ Отменить загрузку",
        'en': "❌ Cancel upload",
        'zh': "❌ 取消上传"
    },
    'upload_cancelled': {
        'uz': "❌ Hujjat yuklash bekor qilindi",
        'ru': "❌ Загрузка документа отменена",
        'en': "❌ Document upload cancelled",
        'zh': "❌ 文件上传已取消"
    },
    'back_main': {
        'uz': "🔙 Asosiy menyu",
        'ru': "🔙 Главное меню",
        'en': "🔙 Main menu",
        'zh': "🔙 主菜单"
    },
    'ai_wait': {
        'uz': "⏳ AI javobini tayyorlayapman...",
        'ru': "⏳ Подготавливаю ответ AI...",
        'en': "⏳ Preparing AI response...",
        'zh': "⏳ 准备AI回复..."
    },
    'ai_error': {
        'uz': "❌ AI xizmati vaqtincha ishlamayapti",
        'ru': "❌ AI сервис временно не работает",
        'en': "❌ AI service is temporarily unavailable",
        'zh': "❌ AI服务暂时不可用"
    },
    'clear_chat': {
        'uz': "🧹 Suhbatni tozalash",
        'ru': "🧹 Очистить чат",
        'en': "🧹 Clear chat",
        'zh': "🧹 清空聊天"
    },
    'not_admin': {
        'uz': "❌ Bu amalni faqat admin bajarishi mumkin!",
        'ru': "❌ Это действие может выполнять только админ!",
        'en': "❌ Only admin can perform this action!",
        'zh': "❌ 只有管理员可以执行此操作!"
    },
    'delete_success': {
        'uz': "✅ Hujjat muvaffaqiyatli o'chirildi!",
        'ru': "✅ Документ успешно удален!",
        'en': "✅ Document deleted successfully!",
        'zh': "✅ 文件删除成功!"
    },
    'delete_cancelled': {
        'uz': "❌ Hujjat o'chirish bekor qilindi",
        'ru': "❌ Удаление документа отменено",
        'en': "❌ Document deletion cancelled",
        'zh': "❌ 文件删除已取消"
    },
    'delete_error': {
        'uz': "❌ Hujjat o'chirishda xatolik",
        'ru': "❌ Ошибка при удалении документа",
        'en': "❌ Error deleting document",
        'zh': "❌ 删除文件错误"
    },
    'select_menu': {
        'uz': "Iltimos, menyudan tanlang",
        'ru': "Пожалуйста, выберите из меню",
        'en': "Please select from menu",
        'zh': "请从菜单中选择"
    },
    'land_areas': {
        'uz': "🏞️ Bo'sh yer maydonlari",
        'ru': "🏞️ Свободные земельные участки",
        'en': "🏞️ Vacant land areas",
        'zh': "🏞️ 空地面积"
    },
    'add_land_area': {
        'uz': "➕ Bo'sh yer maydoni qo'shish",
        'ru': "➕ Добавить свободный участок",
        'en': "➕ Add vacant land area",
        'zh': "➕ 添加空地"
    },
    'manage_land_areas': {
        'uz': "⚙️ Bo'sh yer maydonlarini boshqarish",
        'ru': "⚙️ Управление свободными участками",
        'en': "⚙️ Manage vacant land areas",
        'zh': "⚙️ 管理空地"
    },
    'land_area_name': {
        'uz': "📝 Maydon nomini kiriting:",
        'ru': "📝 Введите название участка:",
        'en': "📝 Enter area name:",
        'zh': "📝 输入区域名称:"
    },
    'land_area_size': {
        'uz': "📏 Maydon hajmini kiriting (gektar):",
        'ru': "📏 Введите площадь участка (гектар):",
        'en': "📏 Enter area size (hectares):",
        'zh': "📏 输入区域大小 (公顷):"
    },
    'land_coordinates': {
        'uz': "📍 Koordinatalarni kiriting (masalan: 41.0256, 70.1432):",
        'ru': "📍 Введите координаты (например: 41.0256, 70.1432):",
        'en': "📍 Enter coordinates (e.g.: 41.0256, 70.1432):",
        'zh': "📍 输入坐标 (例如: 41.0256, 70.1432):"
    },
    'land_description': {
        'uz': "📝 Maydon tavsifini kiriting:",
        'ru': "📝 Введите описание участка:",
        'en': "📝 Enter area description:",
        'zh': "📝 输入区域描述:"
    },
    'land_investment': {
        'uz': "💰 Investitsiya talablarini kiriting:",
        'ru': "💰 Введите требования к инвестициям:",
        'en': "💰 Enter investment requirements:",
        'zh': "💰 输入投资要求:"
    },
    'land_contact': {
        'uz': "📞 Mas'ul shaxsni kiriting:",
        'ru': "📞 Введите ответственное лицо:",
        'en': "📞 Enter contact person:",
        'zh': "📞 输入联系人:"
    },
    'land_block_code': {
        'uz': "🏗️ Blok kodini tanlang:",
        'ru': "🏗️ Выберите код блока:",
        'en': "🏗️ Select block code:",
        'zh': "🏗️ 选择区块代码:"
    },
    'land_photo': {
        'uz': "📷 Rasm yuklang (ixtiyoriy):",
        'ru': "📷 Загрузите фото (необязательно):",
        'en': "📷 Upload photo (optional):",
        'zh': "📷 上传照片 (可选):"
    },
    'land_success': {
        'uz': "✅ Bo'sh yer maydoni muvaffaqiyatli qo'shildi!",
        'ru': "✅ Свободный участок успешно добавлен!",
        'en': "✅ Vacant land area successfully added!",
        'zh': "✅ 空地添加成功!"
    },
    'land_list': {
        'uz': "📋 Bo'sh yer maydonlari ro'yxati",
        'ru': "📋 Список свободных участков",
        'en': "📋 Vacant land areas list",
        'zh': "📋 空地列表"
    },
    'land_edit': {
        'uz': "✏️ Maydonni tahrirlash",
        'ru': "✏️ Редактировать участок",
        'en': "✏️ Edit area",
        'zh': "✏️ 编辑区域"
    },
    'land_delete': {
        'uz': "🗑️ Maydonni o'chirish",
        'ru': "🗑️ Удалить участок",
        'en': "🗑️ Delete area",
        'zh': "🗑️ 删除区域"
    },
    'no_land_areas': {
        'uz': "📭 Hali hech qanday bo'sh yer maydoni qo'shilmagan",
        'ru': "📭 Свободные участки еще не добавлены",
        'en': "📭 No vacant land areas added yet",
        'zh': "📭 尚未添加任何空地"
    },
    'skip_photo': {
        'uz': "➡️ Rasmni o'tkazib yuborish",
        'ru': "➡️ Пропустить фото",
        'en': "➡️ Skip photo",
        'zh': "➡️ 跳过照片"
    },
    'land_area_status': {
        'uz': "📊 Maydon holati:",
        'ru': "📊 Статус участка:",
        'en': "📊 Area status:",
        'zh': "📊 区域状态:"
    },
    'status_available': {
        'uz': "✅ Mavjud",
        'ru': "✅ Доступен",
        'en': "✅ Available",
        'zh': "✅ 可用"
    },
    'status_reserved': {
        'uz': "⏳ Band qilingan",
        'ru': "⏳ Забронирован",
        'en': "⏳ Reserved",
        'zh': "⏳ 已预订"
    },
    'status_sold': {
        'uz': "💰 Sotilgan",
        'ru': "💰 Продан",
        'en': "💰 Sold",
        'zh': "💰 已售出"
    },
    'land_delete_success': {
        'uz': "✅ Maydon muvaffaqiyatli o'chirildi!",
        'ru': "✅ Участок успешно удален!",
        'en': "✅ Area deleted successfully!",
        'zh': "✅ 区域删除成功!"
    },
    'benefits_info': {
        'uz': """🏆 *Angren EIZ Imtiyozlari*

*Investorlar quyidagi imtiyozlardan foydalanish huquqiga ega:*

💰 *FOYDA SOLIG'I IM TIYOZLARI*
• 3-5 million dollar investitsiya uchun: 3 yil soliqdan ozod
• 5-15 million dollar investitsiya uchun: 5 yil soliqdan ozod  
• 15 million dollar va undan ortiq investitsiya uchun: 10 yil soliqdan ozod

🏗️ *YER, MULK VA SUV SOLIG'I IM TIYOZLARI*
• 0.3-3 million dollar investitsiya uchun: 3 yil soliqdan ozod
• 3-5 million dollar investitsiya uchun: 5 yil soliqdan ozod
• 5-10 million dollar investitsiya uchun: 7 yil soliqdan ozod
• 10 million dollar va undan ortiq investitsiya uchun: 10 yil soliqdan ozod

📞 *Batafsil ma'lumot uchun:* +99871 5028202""",
        'ru': """🏆 *Льготы в Angren EIZ*

*Инвесторы имеют право на следующие льготы:*

💰 *ЛЬГОТЫ ПО НАЛОГУ НА ПРИБЫЛЬ*
• При инвестициях 3-5 млн. долларов: освобождение на 3 года
• При инвестициях 5-15 млн. долларов: освобождение на 5 лет
• При инвестициях 15 млн. долларов и более: освобождение на 10 лет

🏗️ *ЛЬГОТЫ ПО НАЛОГАМ НА ЗЕМЛЮ, ИМУЩЕСТВО И ВОДУ*
• При инвестициях 0.3-3 млн. долларов: освобождение на 3 года
• При инвестициях 3-5 млн. долларов: освобождение на 5 лет
• При инвестициях 5-10 млн. долларов: освобождение на 7 лет
• При инвестициях 10 млн. долларов и более: освобождение на 10 лет

📞 *Подробная информация:* +99871 5028202""",
        'en': """🏆 *Benefits in Angren EIZ*

*Investors are entitled to the following benefits:*

💰 *PROFIT TAX BENEFITS*
• For investments of 3-5 million dollars: 3 years tax exemption
• For investments of 5-15 million dollars: 5 years tax exemption
• For investments of 15 million dollars and more: 10 years tax exemption

🏗️ *LAND, PROPERTY AND WATER TAX BENEFITS*
• For investments of 0.3-3 million dollars: 3 years tax exemption
• For investments of 3-5 million dollars: 5 years tax exemption
• For investments of 5-10 million dollars: 7 years tax exemption
• For investments of 10 million dollars and more: 10 years tax exemption

📞 *Detailed information:* +99871 5028202""",
        'zh': """🏆 *安格伦经济特区优惠政策*

*投资者享有以下优惠政策:*

💰 *利润税优惠*
• 投资3-5百万美元: 免征3年
• 投资5-15百万美元: 免征5年
• 投资15百万美元及以上: 免征10年

🏗️ *土地、财产和水税优惠*
• 投资0.3-3百万美元: 免征3年
• 投资3-5百万美元: 免征5年
• 投资5-10百万美元: 免征7年
• 投资10百万美元及以上: 免征10年

📞 *详细信息:* +99871 5028202"""
    },
    'utility_prices_info': {
        'uz': """⚡ *Kommunal to'lov narxlari va Soliqlar*

*Angren EIZ dagi investorlar uchun asosiy tariflar va soliq stavkalari (QQS siz):*

🔌 *Elektr energiyasi (1 kVt/soat):*
• **1 000 so'm** (~ 0.08 USD)

🔥 *Tabiiy gaz (1 m³):*
• **1 800 so'm** (~ 0.15 USD)

💧 *Ichimlik suvi (1 m³):*
• **16 800 so'm** (~ 1.4 USD)

🚧 *Oqova suv / Kanalizatsiya (1 m³):*
• **3 360 so'm** (~ 0.3 USD)

💧 *Yer usti suvlari (1 m³):*
• **700 so'm** (~ 0.06 USD)

🌊 *Yer osti suvlari (1 m³):*
• **850 so'm** (~ 0.07 USD)

---
💰 *Yer Solig'i*
• **Toshkent viloyatida qishloq xo'jaligiga mo'ljallanmagan yer uchun baza soliq stavkasi (yillik):**
• **40.7 million so'm** (~ 3382 USD)

📞 *Batafsil ma'lumot uchun:* +99871 5028202""",
        'ru': """⚡ *Цены на коммунальные услуги и Налоги*

*Основные тарифы и налоговые ставки для инвесторов в Angren EIZ (без НДС):*

🔌 *Электроэнергия (1 кВт/ч):*
• **1 000 сум** (~ 0.08 USD)

🔥 *Природный газ (1 м³):*
• **1 800 сум** (~ 0.15 USD)

💧 *Питьевая вода (1 м³):*
• **16 800 сум** (~ 1.4 USD)

🚧 *Сточные воды / Канализация (1 м³):*
• **3 360 сум** (~ 0.3 USD)

💧 *Поверхностные воды (1 м³):*
• **700 сум** (~ 0.06 USD)

🌊 *Подземные воды (1 м³):*
• **850 сум** (~ 0.07 USD)

---
💰 *Земельный Налог*
• **Базовая ставка земельного налога для земли несельскохозяйственного назначения в Ташкентской области (годовая):**
• **40.7 млн. сум** (~ 3382 USD)

📞 *Подробная информация:* +99871 5028202""",
        'en': """⚡ *Utility Prices and Taxes*

*Main tariffs and tax rates for investors in Angren FEZ (excluding VAT):*

🔌 *Electricity (1 kWh):*
• **1,000 UZS** (~ 0.08 USD)

🔥 *Natural Gas (1 m³):*
• **1,800 UZS** (~ 0.15 USD)

💧 *Drinking Water (1 m³):*
• **16,800 UZS** (~ 1.4 USD)

🚧 *Wastewater / Sewerage (1 m³):*
• **3,360 UZS** (~ 0.3 USD)

💧 *Surface Water (1 m³):*
• **700 UZS** (~ 0.06 USD)

🌊 *Groundwater (1 m³):*
• **850 UZS** (~ 0.07 USD)

---
💰 *Land Tax*
• **Basic land tax rate for non-agricultural land in Tashkent region (annual):**
• **40.7 million UZS** (~ 3382 USD)

📞 *Contact for information:* +99871 5028202""",
        'zh': """⚡ *公用事业价格和税收*

*安格伦经济特区投资者的主要关税和税率 (不含增值税):*

🔌 *电力 (1千瓦时):*
• **1,000 苏姆** (~ 0.08 美元)

🔥 *天然气 (1立方米):*
• **1,800 苏姆** (~ 0.15 美元)

💧 *饮用水 (1立方米):*
• **16,800 苏姆** (~ 1.4 美元)

🚧 *废水/下水道 (1立方米):*
• **3,360 苏姆** (~ 0.3 美元)

💧 *地表水 (1立方米):*
• **700 苏姆** (~ 0.06 美元)

🌊 *地下水 (1立方米):*
• **850 苏姆** (~ 0.07 美元)

---
💰 *土地税*
• **塔什干地区非农业用地的基本土地税率 (年度):**
• **40.7 百万苏姆** (~ 3382 美元)

📞 *联系方式:* +99871 5028202"""
    },
    'tasks_info': {
        'uz': """*Angren EIZ vazifalari:* - yuqori qo'shilgan qiymatga ega mahsulot ishlab chiqarish bo'yicha zamonaviy, yuqori texnologiyali ishlab chiqarishlarni barpo etish va ularning samarai faoliyat yuritishi uchun investitsiyalar, eng avvalo to'g'ridan to'g'ri investitsiyalarni jalb etish borasida qulay shart-sharoitlarni shakllantirish;
- erkin iqtisodiy zona ga kiruvchi mintaqaning ishlab chiqarish va resurs salohiyatidan kompleks va samarali foydalanishni ta'minlash, mineral-xom ashyo resurslarini yanada chuqur qayta ishlash bo'yicha yangi ishlab chiqarishlarni barpo etish;
- erkin iqtisodiy zona ve umuman respublika korxonalari o'rtasida mustahkam kooperatsiya aloqali o'rnatish hamda sanoat kooperatsiyasini rivojlantirish asosida mahalliy xom ashyo va materiallar negizida yuqori texnologiyali mahsulot ishlab chiqarishni mahalliylashtirish jarayonlarini chuqurlashtirish;
- transport, muhandislik-kommunikatsiya ve ijtimoiy infratuzilmani jadal rivojlantirish hamda ulardan samarali foydalanish, 'Angren' logistika markazi salohiyatini, yuklarni avtomobil ve konteynerlarda tashish borasida yaratilgan tizimni yanada rivojlantirish hamda ulardan keng ko'lamda foydalanishni ta'minlash.""",
        'ru': """*Задачи Angren EIZ:* - формирование благоприятных условий для привлечения инвестиций, прежде всего прямых иностранных инвестиций, создания современных, высокотехнологичных производств, выпускающих конкурентоспособную на внутреннем и мировом рынках продукцию с высокой добавленной стоимостью;
- обеспечение комплексного и эффективного использования производственного и ресурсного потенциала региона, входящего в свободную экономическую зону, создание новых производств по глубокой переработке минерально-сырьевых ресурсов;
- установление прочных кооперационных связей между свободной экономической зоной и предприятиями в целом республики и углубление процессов локализации высокотехнологичной продукции на основе местного сырья и материалов за счет развития промышленной кооперации;
- ускоренное развитие и эффективное использование транспортной, инженерно-коммуникационной и социальной инфраструктуры, дальнейшее развитие потенциала логистического центра 'Ангрен', системы, созданной для перевозки грузов на автомобилях и контейнерах, и обеспечение их широкого использования.""",
        'en': """*Tasks of Angren EIZ:* - creation of favorable conditions for attracting investments, primarily foreign direct investments, for the construction of modern, high-tech production facilities that produce high value-added products and their effective operation;
- ensuring comprehensive and efficient use of the production and resource potential of the region entering the free economic zone, and establishing new production facilities for deeper processing of mineral raw materials;
- establishing strong cooperation ties between the free economic zone and enterprises throughout the republic, and deepening the localization process of high-tech products based on local raw materials and materials through the development of industrial cooperation;
- accelerating the development and efficient use of transport, engineering-communication and social infrastructure, further developing the potential of the 'Angren' logistics center, the system created for transporting goods in vehicles and containers, and ensuring their large-scale use.""",
        'zh': """*安格伦经济特区的任务:* - 为吸引投资创造有利条件，首先是吸引外国直接投资，建设现代化、高科技的生产设施，生产高附加值产品并确保其有效运作；
- 确保进入经济特区的地区生产和资源潜力的全面有效利用，建立新的矿产原材料深加工生产设施；
- 建立自由经济区与整个共和国企业之间的牢固合作关系，通过发展产业合作，深化基于本地原材料和材料的高科技产品本地化进程；
- 加快发展和有效利用交通、工程通信和社会基础设施，进一步发展'安格伦'物流中心的潜力，开发为在汽车和集装箱中运输货物而创建的系统，并确保其广泛使用。"""
    },
    'infra_electricity': {
        'uz': """⚡ *Elektr ta'minoti*

«Angren» erkin iqtisodiy zonasiga yaqin hududlarda 2 ta issiqlik elektr stansiyasi va 1 ta gidro elektr stansiya faoliyat ko'rsatadi.

• «Yangi Angren» IES AJ — quvvati 2 100 MVt  
• «Angren» IES AJ — quvvati 392 MVt  
• «Ohangaron» GES — quvvati 21 MVt""",
        'ru': """⚡ *Электроснабжение*

Вблизи СЭЗ «Ангрен» функционируют 2 ТЭС и 1 ГЭС.

• АО «Новый Ангрен» ТЭС — 2 100 МВт  
• АО «Ангрен» ТЭС — 392 МВт  
• ГЭС «Ахангаран» — 21 МВт""",
        'en': """⚡ *Electricity Supply*

Near Angren FEZ, 2 thermal power plants and 1 hydro power plant operate.

• Yangi Angren TPP — 2,100 MW  
• Angren TPP — 392 MW  
• Ohangaron HPP — 21 MW""",
        'zh': """⚡ *电力供应*

安格伦经济特区附近有2个热电厂和1个水电站。

• 新安格伦热电厂 — 2,100 兆瓦  
• 安格伦热电厂 — 392 兆瓦  
• 奥汉加龙水电站 — 21 兆瓦"""
    },
    'infra_gas': {
        'uz': """🔥 *Gaz ta'minoti*

Ohangaron–Pungan magistral gaz quvuri EIZ hududi orqali o'tadi va barcha sanoat maydonchalariga yuqori bosimdagi gaz tarmoqlari ulangan.

Bosim 2010-yilda qurilgan GTS tomonidan ta'minlanadi.""",
        'ru': """🔥 *Газоснабжение*

Через территорию СЭЗ проходит магистральный газопровод Охангарон–Пунган.

Стабильность давления обеспечивает ГРС, построенная в 2010 году.""",
        'en': """🔥 *Gas Supply*

The Ohangaron–Pungan gas pipeline passes through the FEZ.

Stable pressure is provided by a gas distribution station built in 2010.""",
        'zh': """🔥 *天然气供应*

奥汉加龙-蓬甘天然气主管道穿过经济特区。

压力稳定性由2010年建造的配气站提供。"""
    },
    'infra_roads': {
        'uz': """🚗 *Avtomobil yo'llari*

Angren EIZ orqali Farg'ona vodiysini markaziy hududlar bilan bog'lovchi avtomobil trassasi o'tadi.

Yo'l E-007 va AN-7 yo'nalishlarining bir qismidir.""",
        'ru': """🚗 *Автомобильные дороги*

Через СЭЗ «Ангрен» проходит трасса, соединяющая центр страны с Ферганской долиной.

Она входит в маршруты E-007 и AN-7.""",
        'en': """🚗 *Roads*

A highway connecting central Uzbekistan with the Fergana Valley passes through Angren FEZ.

It is part of the E-007 and AN-7 routes.""",
        'zh': """🚗 *道路*

连接乌兹别克斯坦中部与费尔干纳山谷的高速公路穿过安格伦经济特区。

它是E-007和AN-7路线的一部分。"""
    },
    'infra_railway': {
        'uz': """🚆 *Temir yo'llari*

Angren EIZ hududida 95 km temir yo'l mavjud.

3 stansiya: Aqcha, Angren, Abliq.

2010-yilda liniya elektrlashtirilib, yuk yetkazish muddati 2 baravar qisqardi.""",
        'ru': """🚆 *Железные дороги*

В СЭЗ «Ангрен» имеется 95 км железных дорог.

3 станции: Акча, Ангрен, Аблык.

Электрификация в 2010 году сократила сроки доставки в 2 раза.""",
        'en': """🚆 *Railways*

Angren FEZ has 95 km of railways.

3 stations operate: Aqcha, Angren, Abliq.

Electrification in 2010 reduced delivery time by half.""",
        'zh': """🚆 *铁路*

安格伦经济特区有95公里的铁路。

3个车站: 阿克恰站、安格伦站、阿布里克站。

2010年的电气化使交货时间缩短了一半。"""
    },
    'investment_why': {
        'uz': """💰 *Nima uchun "Angren" EIZga investitsiya kiritish kerak?*

1️⃣ *Soliq imtiyozlari*: «Angren» EIZ hududida alohida soliq rejimi amal qiladi;

2️⃣ *Bojxona imtiyozlari*: O'zbekistonda ishlab chiqarilmaydigan import qilinadigan asbob-uskunalar, butlovchi buyumlar va materiallarga bojxona imtiyozlari mavjud;

3️⃣ *Logistika imkoniyatlari*: Transport-kommunikatsiya aloqasi rivojlangan, «Angren» xalqaro logistika markazi mavjud;

4️⃣ *Tayyor infratuzilma*: Ishlab chiqarish va muhandislik-kommunikatsiya infratuzilmasi mavjud;

5️⃣ *Qulay geografik joylashuv*: Markaziy Osiyo ve MDH bozoriga kirish imkoniyati;

6️⃣ *Bozor imkoniyatlari*: 300 millionga yaqin aholisi bo'lgan Markaziy Osiyo va MDH mamlakatlari bozoriga kirish mumkin.""",
        'ru': """💰 *Почему стоит инвестировать в "Angren" EIZ?*

1️⃣ *Налоговые льготы*: На территории «Ангрен» EIZ действует особый налоговый режим;

2️⃣ *Таможенные льготы*: Существуют таможенные льготы на импортируемое оборудование, комплектующие и материалы, не производимые в Узбекистане;

3️⃣ *Логистические возможности*: Развита транспортно-коммуникационная связь, существует международный логистический центр «Ангрен»;

4️⃣ *Готовая инфраструктура*: Имеется производственная и инженерно-коммуникационная инфраструктура;

5️⃣ *Удобное географическое расположение*: Доступ к рынкам Центральной Азии и СНГ;

6️⃣ *Рыночные возможности*: Доступ к рынку стран Центральной Азии и СНГ с населением около 300 миллионов человек.""",
        'en': """💰 *Why invest in "Angren" EIZ?*

1️⃣ *Tax benefits*: A special tax regime applies in the "Angren" FEZ territory;

2️⃣ *Customs benefits*: There are customs benefits for imported equipment, components and materials not produced in Uzbekistan;

3️⃣ *Logistics opportunities*: Transport and communication links are developed, the "Angren" international logistics center exists;

4️⃣ *Ready infrastructure*: Production and engineering-communication infrastructure is available;

5️⃣ *Convenient geographical location*: Access to Central Asian and CIS markets;

6️⃣ *Market opportunities*: Access to the Central Asian and CIS markets with a population of about 300 million people.""",
        'zh': """💰 *为什么投资"安格伦"经济特区?*

1️⃣ *税收优惠*: "安格伦"经济特区内实行特殊税收制度；

2️⃣ *海关优惠*: 对乌兹别克斯坦不生产的进口设备、零部件和材料实行海关优惠；

3️⃣ *物流机会*: 交通通信联系发达，设有"安格伦"国际物流中心；

4️⃣ *现成基础设施*: 拥有生产和工程通信基础设施；

5️⃣ *便利的地理位置*: 可进入中亚和独联体市场；

6️⃣ *市场机会*: 可进入人口约3亿的中亚和独联体国家市场。"""
    },
    'investment_start': {
        'uz': """📋 *Biznesni qanday boshlash lozim?*
*Investitsiya buyurtmanomasini berish ve ko'rib chiqish tartibi*

O'zbekiston Respublikasining 2020-yil 17-fevraldagi 604-sonli Qonuniga muvofiq erkin iqtisodiy zonalar hududiga investitsiya loyihasini joylashtirish uchun EIZ Direksiyasiga investitsiya talabnomasini taqdim etiladi.

Investitsiya buyurtmanomasi investor tomonidan maxsus iqtisodiy zonaning direksiyasiga beriladi.

*Investitsiya buyurtmanomasiga quyidagilar ilova qilinadi:*
• yuridik shaxs ustavining va yuridik shaxs davlat ro'yxatdan o'tkazilganligi to'g'risidagi guvohnomaning ko'chirma nusxalari (investor — yuridik shaxs uchun);
• shaxsni tasdiqlovchi hujjatning ko'chirma nusxasi (investor — jismoniy shaxs uchun);
• investitsiya loyihasining biznes-rejasi yoki texnik-iqtisodiy asosi;
• investitsiya bitimining loyihasi.

*Investitsiya buyurtmanomasida quyidagilar ko'rsatiladi:*
• yuridik shaxsga berilgan soliq to'lovchining identifikatsiya raqami;
• chet el yuridik shaxsi uchun tegishli chet davlatning qonun hujjatlariga muvofiq soliq to'lovchi identifikatsiya raqamining o'xshashi.

*Chet el yuridik shaxslari uchun:*
Chet el yuridik shaxslari tomonidan taqdim etilgan hujjatlarni legallashtirish talab qilinmaydi, agar:
• hujjatlarga apostil qo'yilgan bo'lsa;
• hujjatlar shartlashayotgan taraflardan birining hududida tayyorlanganligi yoxud muassasa yoki maxsus vakolat berilgan shaxs tomonidan ularning vakolati doirasida ve belgilangan shaklda tasdiqlanganligi O'zbekiston Respublikasinin xalqaro shartnomalarida belgilangan bo'lsa, bu hujjatlar boshqa shartlashuvchi taraflarning hududlarida biron-bir maxsus guvohnomasiz qabul qilinadi.""",
        'ru': """📋 *Как начать бизнес?*
*Порядок подачи и рассмотрения инвестиционной заявки*

В соответствии с Законом Республики Узбекистан № 604 от 17 февраля 2020 года для размещения инвестиционного проекта на территории свободной экономической зоны в Дирекцию EIZ подается инвестиционная заявка.

Инвестиционная заявка подается инвестором в дирекцию специальной экономической зоны.

*К инвестиционной заявке прилагаются:*
• копии устава юридического лица и свидетельства о государственной регистрации юридического лица (для инвестора - юридического лица);
• копия документа, удостоверяющего личность (для инвестора - физического лица);
• бизнес-план или технико-экономическое обоснование инвестиционного проекта;
• проект инвестиционного соглашения.

*В инвестиционной заявке указываются:*
• идентификационный номер налогоплательщика, присвоенный юридическому лицу;
• для иностранного юридического лица - аналог идентификационного номера налогоплательщика в соответствии с законодательными актами соответствующего иностранного государства.

*Для иностранных юридических лиц:*
Легализация документов, представляемых иностранными юридическими лицами, не требуется, если:
• на документах проставлен апостиль;
• если в международных договорах Республики Узбекистан установлено, что документы, составленные на территории одной из договаривающихся сторон или удостоверенные учреждением или специально уполномоченным лицом в пределах их компетенции и по установленной форме, принимаются на территориях других договаривающихся сторон без какого-либо специального удостоверения.""",
        'en': """📋 *How to start a business?*
*Procedure for submitting and considering investment applications*

In accordance with Law No. 604 of the Republic of Uzbekistan dated February 17, 2020, an investment application is submitted to the FEZ Directorate for placement of an investment project in the free economic zone territory.

The investment application is submitted by the investor to the special economic zone directorate.

*The investment application must be accompanied by:*
• copies of the charter of the legal entity and certificate of state registration of the legal entity (for investor - legal entity);
• copy of identity document (for investor - individual);
• business plan or feasibility study of the investment project;
• draft investment agreement.

*The investment application must indicate:*
• taxpayer identification number assigned to the legal entity;
• for foreign legal entities - equivalent of taxpayer identification number according to the legislative acts of the relevant foreign country.

*For foreign legal entities:*
Legalization of documents submitted by foreign legal entities is not required if:
• an apostille is affixed to the documents;
• if international treaties of the Republic of Uzbekistan establish that documents drawn up in the territory of one of the contracting parties or certified by an institution or specially authorized person within their competence and in the established form are accepted in the territories of other contracting parties without any special certification.""",
        'zh': """📋 *如何开展业务?*
*投资申请提交和审议程序*

根据乌兹别克斯坦共和国2020年2月17日第604号法律，为在经济特区境内安置投资项目，需向经济特区管理局提交投资申请。

投资申请由投资者提交给特别经济区管理局。

*投资申请需附以下文件:*
• 法人章程和法人国家注册证书副本(针对法人投资者)；
• 身份证明文件副本(针对个人投资者)；
• 投资项目的商业计划或技术经济论证；
• 投资协议草案。

*投资申请需注明:*
• 分配给法人的纳税人识别号；
• 对于外国法人，需提供根据相关外国国家法律文件规定的纳税人识别号等效文件。

*对于外国法人:*
如果满足以下条件，则无需对外国法人提交的文件进行认证：
• 文件已加注海牙认证；
• 如果乌兹别克斯坦共和国国际条约规定，在一缔约方领土内制作或由机构或特别授权人在其权限范围内按规定形式认证的文件，在其他缔约方领土内无需任何特别认证即可接受。"""
    },
    'investment_selection': {
        'uz': """📊 *Investitsiya loyihalarini tanlab olish*

Taqdim etilgan investitsiya buyurtmanomasi va unga ilova qilingan hujjatlarni ko'rib chiqish hamda investitsiya loyihasini EIZ hududida joylashtirish to'g'risidagi qaror EIZ direksiyasi tomonidan *10 ish kunida* qabul qilinadi.""",
        'ru': """📊 *Отбор инвестиционных проектов*

Рассмотрение представленной инвестиционной заявки и приложенных к ней документов и принятие решения о размещении инвестиционного проекта на территории EIZ осуществляется дирекцией EIZ в течение *10 рабочих дней*.""",
        'en': """📊 *Selection of investment projects*

Consideration of the submitted investment application and attached documents and making a decision on placement of the investment project in the FEZ territory is carried out by the FEZ Directorate within *10 working days*.""",
        'zh': """📊 *投资项目筛选*

经济特区管理局将在*10个工作日内*审议提交的投资申请及所附文件，并就投资项目在经济特区境内安置做出决定。"""
    },
    'business_requirements': {
        'uz': """📝 *Biznes-rejaga qo'yiladigan talablar*

Direksiyaga taqdim etiladigan biznes-rejada quyidagi asosiy qoidalar aks etgan bo'lishi kerak:

• Ishlab chiqarish rejalashtirilayotgan mahsulotning nomi, hajmi va turi;
• Ishlab chiqariladigan mahsulotning taxminiy narxlari va u sotiladigan bozorlar, eksportga yo'naltirilgan mahsulot ishlab chiqarish hajmlari;
• Taklif etilayotgan loyihani sotish uchun zarur infratuzilmaviy va muhandislik inshootlari;
• Ishlab chiqarishni oqilona joylashtirish uchun «Angren» EIZ hududi uchastkasining taxminiy o'lchami;
• Loyihani amalga oshirish davrida xom ashyo bazasining hamda xom ashyo va materiallar bilan ta'minlashning kafolatlangan imkoniyati mavjudligi;
• Ekologik talablarini hisobga olgan holda ishlab chiqarish mo'ljallangan texnologiyaning ta'rifi;
• Foydalanish mo'ljallangan savdo rusumi to'g'risida axborot;
• Iqtisodiy samaradorlik hisob-kitoblari, shuningdek loyihani amalga oshirishning eng samarali texnik, tashkiliy ve iqtisodiy yechimi;
• Taxmin qilingan investitsiyalarning hajmi va turi, qarzga olingan mablag'lar jalb etilgan holda moliyalashtirish manbalari ve taxmin qilingan garov bilan ta'minlash;
• Mahalliylashtirish darajasi va dastlabki 4 belgidan biri darajasida chiqariladigan xom ashyoga taqqoslash bo'yicha O'zbekiston Respublikasi tashqi iqtisodiy faoliyat tovar nomenklaturasi kodi bo'yicha pirovard mahsulot tovar pozitsiyasining o'zgarishi;
• Ishlab chiqarishda foydalanishga mo'ljallangan texnologik asbob-uskunaning xususiyati, uning zamonaviy sifat standartlariga muvofiqligi, loyihada xalqaro standartlarga mos keladigan sifatni boshqarish tiziminin mavjudligi;
• Tashkil etiladigan ish o'rinlari soni; tashkil etilayotgan korxonaning xodimlari shtatini jalb etilgan xodimlar umumiy sonining kamida 95 foizini O'zbekiston Respublikasi fuqarolari orasidan to'ldirish, ularga tajriba va malaka oshirish imkoniyatini berish.""",
        'ru': """📝 *Требования к бизнес-плану*

Бизнес-план, представляемый в Дирекцию, должен отражать следующие основные положения:

• Наименование, объем и вид планируемой к производству продукции;
• Предполагаемые цены производимой продукции и рынки ее сбыта, объемы производства продукции, ориентированной на экспорт;
• Необходимые для реализации предлагаемого проекта инфраструктурные и инженерные сооружения;
• Предполагаемый размер участка территории «Ангрен» EIZ для рационального размещения производства;
• Наличие гарантированной возможности сырьевой базы и обеспечения сырьем и материалами в период реализации проекта;
• Описание технологии, предназначенной для производства с учетом экологических требований;
• Информация о предполагаемой торговой марке;
• Расчеты экономической эффективности, а также наиболее эффективное техническое, организационное и экономическое решение реализации проекта;
• Объем и виды предполагаемых инвестиций, источники финансирования с привлечением заемных средств и предполагаемое обеспечение залогом;
• Уровень локализации и изменение товарной позиции конечного продукта по коду товарной номенклатуры внешнеэкономической деятельности Республики Узбекистан по сравнению с сырьем на уровне одного из первых четырех знаков;
• Характеристика технологического оборудования, предназначенного для использования в производстве, его соответствие современным стандартам качества, наличие в проекте системы управления качеством, соответствующей международным стандартам;
• Количество создаваемых рабочих мест; заполнение штата сотрудников создаваемого предприятия не менее 95 процентов от общего числа привлекаемых сотрудников гражданами Республики Узбекистан, предоставление им возможности повышения опыта и квалификации.""",
        'en': """📝 *Requirements for the business plan*

The business plan submitted to the Directorate must reflect the following main provisions:

• Name, volume and type of products planned for production;
• Estimated prices of manufactured products and markets for their sale, volumes of production of export-oriented products;
• Infrastructure and engineering structures necessary for the implementation of the proposed project;
• Estimated size of the "Angren" FEZ territory site for rational production placement;
• Availability of guaranteed raw material base and supply of raw materials and materials during project implementation;
• Description of technology intended for production, taking into account environmental requirements;
• Information about the intended trademark;
• Economic efficiency calculations, as well as the most effective technical, organizational and economic solution for project implementation;
• Volume and types of expected investments, sources of financing with attraction of borrowed funds and expected collateral;
• Level of localization and change in the commodity position of the final product according to the commodity nomenclature code of foreign economic activity of the Republic of Uzbekistan compared to raw materials at the level of one of the first four digits;
• Characteristics of technological equipment intended for use in production, its compliance with modern quality standards, presence of a quality management system in the project that complies with international standards;
• Number of jobs to be created; filling the staff of the enterprise being established with citizens of the Republic of Uzbekistan for at least 95 percent of the total number of employees involved, providing them with opportunities for experience and qualification improvement.""",
        'zh': """📝 *商业计划要求*

提交给管理局的商业计划必须反映以下主要规定：

• 计划生产产品的名称、数量和类型；
• 制造产品的估计价格及其销售市场，出口导向产品的生产量；
• 实施拟议项目所需的基础设施和工程结构；
• 用于合理布置生产的"安格伦"经济特区用地估计规模；
• 项目实施期间原材料基地和原材料供应有保障的可能性；
• 考虑环保要求的生产技术描述；
• 关于预期商标的信息；
• 经济效益计算，以及项目实施的最有效技术、组织和经济解决方案；
• 预期投资的规模和类型、吸引借贷资金的资金来源和预期抵押担保；
• 本地化水平以及根据乌兹别克斯坦共和国对外经济活动商品分类编码，最终产品商品位置与前四位数字之一的原材料相比的变化；
• 拟用于生产的技术设备特性、其是否符合现代质量标准、项目中是否存在符合国际标准的质量管理体系；
• 要创造的就业岗位数量；企业员工中乌兹别克斯坦共和国公民至少占招聘员工总数的95%，并为他们提供经验和资格提升的机会。"""
    },
    'participant_criteria': {
        'uz': """📋 *"Angren" EIZ qatnashchisini tanlash mezonlari*

Erkin iqtisodiy zonalar hududida amalga oshirish uchun taklif etiladigan investitsiya loyihalariga doir alohida talablar:

✅ EIZ hududida amalga oshirish uchun taklif etiladigan investitsiya loyihalari O'zbekiston Respublikasida ishlab chiqarilmaydigan yoki O'zbekiston Respublikasida ishlab chiqarish hajmlari ichki bozorning ehtiyojlarini qoplamaydigan yangi mahsulot turlarini ishlab chiqarishni nazarda tutgan bo'lishi kerak.

✅ Investitsiya loyihalari O'zbekiston Respublikasi tashqi iqtisodiy faoliyatining tovar nomenklaturasi kodi bo'yicha yakuniy mahsulot tovar pozitsiyasining dastlabki to'rtta belgilaridan birinin darajasida boshlang'ich xom ashyoga nisbatan o'zgarishini yoki qo'shilgan qiymatga ega mahsulot hajmining kamida o'ttiz foiz darajasida ko'payishini nazarda tutishi kerak.

❌ EIZlarda raqobat muhiti yaratilgan, ichki bozor to'yingan yoki ishlab chiqarish hajmlari ichki bozor ehtiyojlarini qoplaydigan o'xshash mahsulot ishlab chiqaradigan mahalliy ishlab chiqaruvchilar mavjud bo'lgan mahsulot turlarini ishlab chiqarishga doir investitsiya loyihalari amalga oshirilishiga yo'l qo'yilmaydi.

✅ Zamonaviy ishlab chiqarishlarni yaratish yoku amaldagi ishlab chiqarishlarni yuqori texnologik asbob-uskunalar ve texnologiyalar bilan jihozlagan holda puxta modernizatsiya qilish;

✅ EIZ ishtirokchilarining xodimlari shtatida O'zbekiston Respublikasi fuqarolari xodimlar umumiy sonining kamida 90% tashkil etishi kerak.

⚠️ *Eslatma:* Ushbu talablar to'liq eksportga yo'naltirilgan investitsiya loyihalari uchun tatbiq etilmaydi.""",
        'ru': """📋 *Критерии отбора участников "Angren" EIZ*

Особые требования к инвестиционным проектам, предлагаемым для реализации на территории свободных экономических зон:

✅ Инвестиционные проекты, предлагаемые для реализации на территории EIZ, должны предусматривать производство новых видов продукции, которые не производятся в Республике Узбекистан или объемы производства которых в Республике Узбекистан не покрывают потребности внутреннего рынка.

✅ Инвестиционные проекты должны предусматривать изменение товарной позиции конечного продукта по сравнению с исходным сырьем на уровне одного из первых восьми знаков кода товарной номенклатуры внешнеэкономической деятельности Республики Узбекистан или увеличение объема продукции с добавленной стоимостью не менее чем на тридцать процентов.

❌ Не допускается реализация инвестиционных проектов, связанных с производством видов продукции, по которым в EIZ создана конкурентная среда, внутренний рынок насыщен или существуют местные производители, производящие аналогичную продукцию, объемы производства которых покрывают потребности внутреннего рынка.

✅ Создание современных производств или тщательная модернизация существующих производств с оснащением высокотехнологичным оборудованием и технологиями;

✅ В штате сотрудников участников EIZ граждане Республики Узбекистан должны составлять не менее 90% от общего числа сотрудников.

⚠️ *Примечание:* Данные требования не применяются к полностью экспортно-ориентированным инвестиционным проектам.""",
        'en': """📋 *Selection criteria for "Angren" FEZ participants*

Special requirements for investment projects proposed for implementation in free economic zones:

✅ Investment projects proposed for implementation in the FEZ territory must provide for the production of new types of products that are not produced in the Republic of Uzbekistan or the production volumes of which in the Republic of Uzbekistan do not meet the needs of the domestic market.

✅ Investment projects must provide for a change in the commodity position of the final product compared to the initial raw material at the level of one of the first eight digits of the commodity nomenclature code of foreign economic activity of the Republic of Uzbekistan or an increase in the volume of value-added products by at least thirty percent.

❌ Implementation of investment projects related to the production of types of products for which a competitive environment has been created in the FEZ, the domestic market is saturated, or there are local producers producing similar products, the production volumes of which meet the needs of the domestic market, is not allowed.

✅ Creation of modern production facilities or thorough modernization of existing production facilities with equipping with high-tech equipment and technologies;

✅ In the staff of FEZ participants, citizens of the Republic of Uzbekistan must constitute at least 90% of the total number of employees.

⚠️ *Note:* These requirements do not apply to fully export-oriented investment projects.""",
        'zh': """📋 *"安格伦"经济特区参与者选择标准*

对建议在自由经济区内实施的投资项目的特殊要求：

✅ 建议在经济特区内实施的投资项目必须规定生产乌兹别克斯坦共和国不生产或其生产量不能满足国内市场需求的新产品类型。

✅ 投资项目必须规定最终产品的商品位置相对于初始原材料在乌兹别克斯坦共和国对外经济活动商品分类编码前八位数字之一水平上的变化，或增值产品量至少增加30%。

❌ 不允许实施与生产在经济特区已形成竞争环境、国内市场饱和或存在生产类似产品且生产量满足国内市场需求的本地生产商的产品类型相关的投资项目。

✅ 创建现代化生产设施或对现有生产设施进行彻底现代化改造，配备高科技设备和技术；

✅ 在经济特区参与者的员工中，乌兹别克斯坦共和国公民必须至少占总员工数的90%。

⚠️ *注：* 这些要求不适用于完全出口导向的投资项目。"""
    },
    'prohibited_activities': {
        'uz': """🚫 *EIZ hududida taqiqlangan faoliyat turlari*

Maxsus iqtisodiy zonalar hududida faoliyatning quyidagi turlarini amalga oshirish taqiqlanadi:

• Ekologik standartlarga va mehnatni muhofaza qilish standartlariga javob bermaydigan ishlab chiqarishni;
• Qurol ve o'q-dorilar ishlab chiqarishni, qurol ve o'q-dorilar savdosini;
• Yadroviy materiallar va radioaktiv moddalar ishlab chiqarishni, yadroviy materiallar va radioaktiv moddalar savdosini;
• Alkogol va tamaki mahsulotlari ishlab chiqarishni;
• Xom teriga ishlov berishni, hayvonlarni haydab boqishni yoki so'yishni;
• Sement, beton, sement klinkeri, g'isht, temir-beton plitalar ishlab chiqarishni, ko'mir, ohak va gipsdan mahsulot ishlab chiqarishni;
• Barcha turdagi chiqindilarni qayta ishlash, parchalash, yoqish, gazlashtirish, ularga kimyoviy vositalar bilan ishlov berish, ularni yakuniy ve (yoki) vaqtincha saqlash ve (yoki) yer ostiga ko'mib tashlashni;
• Neftni qayta ishlash zavodlarini, atom elektr stansiyalarini, yadroviy qurilmalarni, radiatsiyaviy manbalarni, qayta ishlangan yadroviy yoqilg'i, radioaktiv moddalar ve chiqindilar, shuningdek boshqa radioaktiv chiqindilarni saqlash, utilizatsiya qilish ve qayta ishlash uchun mo'ljallangan punktlar hamda qurilmalarni joylashtirishni.

⚠️ *Eslatma:* O'zbekiston Respublikasi Prezidentinin yoki O'zbekiston Respublikasi Vazirlar Mahkamasinin qarorlari bilan maxsus iqtisodiy zonalar hududida faoliyatning ayrim turlariga nisbatan taqiq ve cheklovlar joriy etilishi mumkin.""",
        'ru': """🚫 *Виды деятельности, запрещенные на территории EIZ*

На территории специальных экономических зон запрещается осуществление следующих видов деятельности:

• Производство, не соответствующее экологическим стандартам и стандартам охраны труда;
• Производство оружия и боеприпасов, торговля оружием и боеприпасами;
• Производство ядерных материалов и радиоактивных веществ, торговля ядерными материалами и радиоактивными веществами;
• Производство алкогольной и табачной продукции;
• Обработка сырых шкур, отгонное животноводство или убой животных;
• Производство цемента, бетона, цементного клинкера, кирпича, железобетонных плит, производство продукции из угля, извести и гипса;
• Переработка, утилизация, сжигание, газификация, химическая обработка всех видов отходов, их окончательное и (или) временное хранение и (или) захоронение под землей;
• Размещение нефтеперерабатывающих заводов, атомных электростанций, ядерных установок, радиационных источников, пунктов и сооружений, предназначенных для хранения, утилизации и переработки отработавшего ядерного топлива, радиоактивных веществ и отходов, а также других радиоактивных отходов.

⚠️ *Примечание:* Решениями Президента Республики Узбекистан или Кабинета Министров Республики Узбекистан могут быть введены запреты и ограничения в отношении отдельных видов деятельности на территории специальных экономических зон.""",
        'en': """🚫 *Types of activities prohibited in the FEZ territory*

The following types of activities are prohibited in the territory of special economic zones:

• Production that does not meet environmental standards and labor protection standards;
• Production of weapons and ammunition, trade in weapons and ammunition;
• Production of nuclear materials and radioactive substances, trade in nuclear materials and radioactive substances;
• Production of alcoholic and tobacco products;
• Processing of raw hides, transhumance or slaughter of animals;
• Production of cement, concrete, cement clinker, bricks, reinforced concrete slabs, production of products from coal, lime and gypsum;
• Processing, disposal, incineration, gasification, chemical treatment of all types of waste, their final and/or temporary storage and/or underground burial;
• Placement of oil refineries, nuclear power plants, nuclear installations, radiation sources, points and facilities intended for storage, disposal and processing of spent nuclear fuel, radioactive substances and waste, as well as other radioactive waste.

⚠️ *Note:* By decisions of the President of the Republic of Uzbekistan or the Cabinet of Ministers of the Republic of Uzbekistan, prohibitions and restrictions may be introduced regarding certain types of activities in the territory of special economic zones.""",
        'zh': """🚫 *经济特区内禁止的活动类型*

特别经济区内禁止从事以下活动：

• 不符合环保标准和劳动保护标准的生产；
• 武器弹药的生产、武器弹药贸易；
• 核材料和放射性物质的生产、核材料和放射性物质贸易；
• 酒精和烟草产品的生产；
• 生皮加工、游牧畜牧业或动物屠宰；
• 水泥、混凝土、水泥熟料、砖、钢筋混凝土板的生产，煤炭、石灰和石膏产品的生产；
• 各类废物的加工、处置、焚烧、气化、化学处理，其最终和/或临时储存和/或地下填埋；
• 炼油厂、核电站、核装置、辐射源、用于储存、处置和处理乏核燃料、放射性物质和废物以及其他放射性废物的站点和设施的安置。

⚠️ *注：* 根据乌兹别克斯坦共和国总统或乌兹别克斯坦共和国内阁的决定，可对特别经济区境内的某些活动类型实行禁令和限制。"""
    },
    'registration_procedure': {
        'uz': """📄 *"Angren" EIZ qatnashchisini ro'yxatdan o'tkazish*

| **Investor** | EIZ qatnashchisini ro'yxatdan o'tkazish. Investor EIZ direksiyasi tomonidan investitsiya loyihasini amalga oshirish maqsadga muvofiqligi to'g'risidagi qarori olingan kundan boshlab, investor tomonidan tashkil etilgan tadbirkorlik subyektini davlat ro'yxatdan o'tkazish uchun EIZ joylashgan hududdagi ro'yxatdan o'tkazuvchi organga hujjatlarni taqdim etadi. | 5 ish kunida |
| **Direksiya va investor** | Yuridik shaxs investitsiya bitimi imzolanganidan ve EIZ ishtirokchilarinin reestriga kiritilganidan keyin EIZ ishtirokchisi maqomini oladi. EIZ ishtirokchilarining reestriga kiritish uchun investor tomonidan tashkil etilgan yuridik shaxs EIZ direksiyasiga yuridik shaxs sifatida davlat ro'yxatdan o'tkazilganlik to'g'risidagi guvohnomaning ko'chirma nusxasini va EIZ ishtirokchilarinin reestriga kiritilganlik uchun O'zbekiston Respublikasi Vazirlar Mahkamasi tomonidan belgilanadigan miqdordagi to'lovni to'laganligini tasdiqlovchi hujjatni taqdim etadi. | 2 ish kunida |
| **Direksiya** | Yuridik shaxsni EIZ ishtirokchilarinin reestriga kiritadi ve O'zbekiston Respublikasi Vazirlar Mahkamasi tomonidan tasdiqlangan shakldagi EIZ ishtirokchisi guvohnomasini beradi. | EIZ qatnashchisi maqomini olgan kundan boshlab 2 ish kunida |
| **Direksiya** | Yuridik shaxsni EIZ ishtirokchilarinin reestriga kiritilganidan keyin bir ish kuni ichida bu haqda tegishli soliq, bojxona va statistika organlarini xabardor qiladi. | 1 ish kuni mobaynida""",
        'ru': """📄 *Регистрация участника "Angren" EIZ*

| **Инвестор** | Регистрация участника EIZ. Со дня получения решения дирекции EIZ о целесообразности реализации инвестиционного проекта инвестор представляет в регистрирующий орган по месту нахождения EIZ документы для государственной регистрации созданного инвестором субъекта предпринимательства. | В течение 5 рабочих дней |
| **Дирекция и инвестор** | Юридическое лицо приобретает статус участника EIZ после подписания инвестиционного соглашения и внесения в реестр участников EIZ. Для внесения в реестр участников EIZ созданное инвестором юридическое лицо представляет в дирекцию EIZ копию свидетельства о государственной регистрации в качестве юридического лица и документ, подтверждающий уплату сбора за внесение в реестр участников EIZ в размере, устанавливаемом Кабинетом Министров Республики Узбекистан. | В течение 2 рабочих дней |
| **Дирекция** | Вносит юридическое лицо в реестр участников EIZ и выдает свидетельство участника EIZ по форме, утвержденной Кабинетом Министров Республики Узбекистан. | В течение 2 рабочих дней со дня приобретения статуса участника EIZ |
| **Дирекция** | В течение одного рабочего дня после внесения юридического лица в реестр участников EIZ уведомляет об этом соответствующие налоговые, таможенные и статистические органы. | В течение 1 рабочего дня""",
        'en': """📄 *Registration of "Angren" FEZ participant*

| **Investor** | Registration of FEZ participant. From the day of receiving the decision of the FEZ Directorate on the feasibility of implementing the investment project, the investor submits documents to the registering authority at the location of the FEZ for state registration of the business entity established by the investor. | Within 5 working days |
| **Directorate and investor** | The legal entity acquires the status of FEZ participant after signing the investment agreement and being entered in the register of FEZ participants. For entry into the register of FEZ participants, the legal entity established by the investor submits to the FEZ Directorate a copy of the certificate of state registration as a legal entity and a document confirming payment of the fee for entry into the register of FEZ participants in the amount established by the Cabinet of Ministers of the Republic of Uzbekistan. | Within 2 working days |
| **Directorate** | Enters the legal entity into the register of FEZ participants and issues a FEZ participant certificate in the form approved by the Cabinet of Ministers of the Republic of Uzbekistan. | Within 2 working days from the date of acquiring FEZ participant status |
| **Directorate** | Within one working day after entering the legal entity into the register of FEZ participants, notifies the relevant tax, customs and statistical authorities. | Within 1 working day""",
        'zh': """📄 *"安格伦"经济特区参与者注册*

| **投资者** | 经济特区参与者注册。自收到经济特区管理局关于投资项目实施可行性的决定之日起，投资者向经济特区所在地的注册机构提交文件，以注册投资者设立的商业实体。 | 5个工作日内 |
| **管理局和投资者** | 法人实体在签署投资协议并被列入经济特区参与者名册后获得经济特区参与者资格。为列入经济特区参与者名册，投资者设立的法人实体需向经济特区管理局提交作为法人的国家注册证书副本以及支付乌兹别克斯坦共和国内阁规定金额的经济特区参与者名册录入费的证明文件。 | 2个工作日内 |
| **管理局** | 将法人实体列入经济特区参与者名册，并颁发乌兹别克斯坦共和国内阁批准格式的经济特区参与者证书。 | 自获得经济特区参与者资格之日起2个工作日内 |
| **管理局** | 在将法人实体列入经济特区参与者名册后的一个工作日内，通知相关税务、海关和统计机构。 | 1个工作日内"""
    },
    'land_allocation': {
        'uz': """🏗️ *"Angren" EIZ qatnashchilariga yer uchastkalari ajratish tartibi*

| **Direksiya** | 1. Maxsus iqtisodiy zonalar direksiyalarining qarorlari bilan ma'qullangan investitsiya buyurtmanomalarida belgilangan hajmlardagi yer uchastkalari maxsus iqtisodiy zonalarin direksiyalari tomonidan elektron onlayn-auksionga chiqariladi.<br>2. Elektron onlayn-auksionga chiqariladigan yer uchastkasinin boshlang'ich narxi hamda har yilgi ijara to'lovi miqdori investitsiya buyurtmanomalarini ko'rib chiqish vaqtida Toshkent viloyati hokimligi qarori bilan belgilanadi. | Direksiya qarori bilan tasdiqlangan investitsiya loyihasi ma'qullangandan so'ng 1 ish kunida |
| **Investor** | 1. Auksionda qatnashish uchun elektron ariza topshiradi.<br>2. Auksion savdosida ishtirok etadi. | 1. 30 kun mobaynida<br>2. 1 ish kuni mobaynida |
| **"Elektron onlayn auksionlarni tashkil etish markazi" DUK** | 1. Auksion natijasi haqidagi bayonning bir nusxasini auksion g'olibiga, bir nusxasini tegishli Direksiyaga yuboradi. | 1 ish kuni mobaynida |
| **Direksiya** | 1. Operatordan auksion natijasi haqidaga bayonni olgan vaqtdan boshlab auksion g'olibiga yer maydonini uzoq muddatli ijaraga berish to'g'risida qaror chiqaradi. | 2 ish kuni mobaynida |
| **Direksiya va investor** | 1. Yer ijara shartnomasini imzolaydi. | 3 ish kuni mobaynida""",
        'ru': """🏗️ *Порядок выделения земельных участков участникам "Angren" EIZ*

| **Дирекция** | 1. Земельные участки в объемах, указанных в инвестиционных заявках, утвержденных решениями дирекций специальных экономических зон, выставляются дирекциями специальных экономических зон на электронный онлайн-аукцион.<br>2. Стартовая цена земельного участка, выставляемого на электронный онлайн-аукцион, а также размер ежегодной арендной платы определяются решением хокимията Ташкентской области при рассмотрении инвестиционных заявок. | В течение 1 рабочего дня после утверждения инвестиционного проекта решением Дирекции |
| **Инвестор** | 1. Подает электронную заявку для участия в аукционе.<br>2. Участвует в аукционе. | 1. В течение 30 дней<br>2. В течение 1 рабочего дня |
| **ГУК "Центр организации электронных онлайн-аукционов"** | 1. Направляет один экземпляр протокола о результатах аукциона победителю аукциона, один экземпляр соответствующей Дирекции. | В течение 1 рабочего дня |
| **Дирекция** | 1. С момента получения протокола о результатах аукциона от оператора выносит решение о предоставлении земельного участка победителю аукциона в долгосную аренду. | В течение 2 рабочих дней |
| **Дирекция и инвестор** | 1. Подписывают договор аренды земли. | В течение 3 рабочих дней""",
        'en': """🏗️ *Procedure for allocation of land plots to "Angren" FEZ participants*

| **Directorate** | 1. Land plots in the volumes specified in investment applications approved by decisions of the directorates of special economic zones are put up for electronic online auction by the directorates of special economic zones.<br>2. The starting price of the land plot put up for electronic online auction and the amount of annual rent are determined by the decision of the Tashkent region khokimiyat when considering investment applications. | Within 1 working day after approval of the investment project by the Directorate decision |
| **Investor** | 1. Submits electronic application to participate in the auction.<br>2. Participates in the auction. | 1. Within 30 days<br>2. Within 1 working day |
| **State Unitary Enterprise "Center for Organization of Electronic Online Auctions"** | 1. Sends one copy of the auction results protocol to the auction winner, one copy to the relevant Directorate. | Within 1 working day |
| **Directorate** | 1. From the moment of receiving the auction results protocol from the operator, makes a decision on providing the land plot to the auction winner for long-term lease. | Within 2 working days |
| **Directorate and investor** | 1. Sign the land lease agreement. | Within 3 working days""",
        'zh': """🏗️ *"安格伦"经济特区参与者土地分配程序*

| **管理局** | 1. 特别经济区管理局决定批准的投资申请中规定面积的土地由特别经济区管理局进行电子在线拍卖。<br>2. 电子在线拍卖土地的起拍价和年租金金额在审议投资申请时由塔什干州政府决定确定。 | 管理局决定批准投资项目后1个工作日内 |
| **投资者** | 1. 提交电子申请参加拍卖。<br>2. 参与拍卖。 | 1. 30天内<br>2. 1个工作日内 |
| **国家单一制企业"电子在线拍卖组织中心"** | 1. 将拍卖结果协议书一份发送给拍卖获胜者，一份发送给相关管理局。 | 1个工作日内 |
| **管理局** | 1. 自收到运营商发来的拍卖结果协议书之时起，做出将土地长期租赁给拍卖获胜者的决定。 | 2个工作日内 |
| **管理局和投资者** | 1. 签署土地租赁协议。 | 3个工作日内"""
    },
    'activity_types': {
        'uz': """🏭 *"Angren" EIZ hududidagi faoliyat turlari*

«Angren» EIZ xo'jalik yurituvchi subyektlari faoliyatining asosiy yo'nalishi erkin iqtisodiy zonaga kiruvchi mintaqanin ishlab chiqarish ve resurs salohiyatidan samarali foydalangan holda jahon bozorlarida raqobatbardosh yuqori qo'silgan qiymatga ega keng ko'lamli yuqori texnologik mahsulot ishlab chiqarish sifatida belgilab qo'yilgan.

«Angren» EIZ hududida minreal xom ashyo resurslarini chuqur qayta ishlash bo'yicha korxonalarni rivojlantirish, mahalliy xom ashyo bazasida yuqori texnologik mahsulot va yaqin kooperatsiya aloqali o'rnatish asosida materiallar ishlab chiqarish hamda erkin iqtisodiy zona korxonalari o'rtasida ve umuman respublika bo'yicha sanoat kooperatsiyasini rivojlantirish uchun barcha shart-sharoitlar yaratilgan.

«Angren» EIZni tashkil etish konsepsiyasidan va tanlangan mezonlardan kelib chiqqan holda maxsus zona hududida quyidagi tarmoqlar ve yo'nalishlardagi korxonalar joylashtiriladi:

🔌 *Elektr va elektronika sanoati:*
• Elektrotexnika
• Elektronika
• Maishiy texnika

⚙️ *Mashinasozlik ve avtomobilsozlik:*
• Qishloq xo'jaligi texnikasi
• Qurilish texnikasi
• Avtomobil komponentlari

🧪 *Kimyo ve neft-kimyo sanoati:*
• Polimer mahsulotlari
• Plastmassa mahsulotlari
• Kimyoviy tozalash vositalari

💊 *Farmatsevtika sanoati:*
• Dori-darmonlar
• Tibbiy buyumlar
• Vitaminlar ve qo'shimchalar

🍎 *Oziq-ovqat sanoati:*
• Meva-sabzavot mahsulotlarini chuqur qayta ishlash
• Go'sht ve sut mahsulotlari
• Konserva mahsulotlari

🏗️ *Qurilish materiallari sanoati:*
• Zamonaviy qurilish materiallari
• Issiqlik izolatsiya materiallari
• Dekorativ materiallar

⛏️ *Konchilik sanoati:*
• Foydali qazilmalarni qayta ishlash
• Mineral xom ashyolarni chuqur qayta ishlash

👞 *Charm-poyabzal sanoati:*
• Charm mahsulotlari
• Poyabzal
• Sumkalar ve aksessuarlar

👕 *Yengil sanoat:*
• To'qimachilik
• Tikuvchilik
• Trikotaj

🚚 *Logistika va xizmat ko'rsatish:*
• Omborxona biznesi
• Transport xizmatlari
• Texnik xizmat ko'rsatish

🔬 *Boshqa yuqori texnologik sanoatlar:*
• Biotexnologiyalar
• Axborot texnologiyalari
• Yangi materiallar""",
        'ru': """🏭 *Виды деятельности на территории "Angren" EIZ*

Основное направление деятельности хозяйствующих субъектов «Ангрен» EIZ определено как производство широкого спектра высокотехнологичной продукции с высокой добавленной стоимостью, конкурентоспособной на мировых рынках, при эффективном использовании производственного и ресурсного потенциала региона, входящего в свободную экономическую зону.

На территории «Ангрен» EIZ созданы все условия для развития предприятий по глубокой переработке минеральных сырьевых ресурсов, производства материалов на основе местной сырьевой базы с установлением тесных кооперационных связей, а также развития промышленной кооперации между предприятиями свободной экономической зоны и в целом по республике.

Исходя из концепции организации «Ангрен» EIZ и выбранных критериев, на территории специальной зоны размещаются предприятия следующих отраслей и направлений:

🔌 *Электротехническая и электронная промышленность:*
• Электротехника
• Электроника
• Бытовая техника

⚙️ *Машиностроение и автомобилестроение:*
• Сельскохозяйственная техника
• Строительная техника
• Автомобильные компоненты

🧪 *Химическая и нефтехимическая промышленность:*
• Полимерные изделия
• Пластмассовые изделия
• Химические чистящие средства

💊 *Фармацевтическая промышленность:*
• Лекарственные препараты
• Медицинские изделия
• Витамины и добавки

🍎 *Пищевая промышленность:*
• Глубокая переработка плодоовощной продукции
• Мясные и молочные продукты
• Консервные продукты

🏗️ *Промышленность строительных материалов:*
• Современные строительные материалы
• Теплоизоляционные материалы
• Декоративные материалы

⛏️ *Горнодобывающая промышленность:*
• Переработка полезных ископаемых
• Глубокая переработка минерального сырья

👞 *Кожевенно-обувная промышленность:*
• Кожевенные изделия
• Обувь
• Сумки и аксессуары

👕 *Легкая промышленность:*
• Текстиль
• Швейные изделия
• Трикотаж

🚚 *Логистика и услуги:*
• Складской бизнес
• Транспортные услуги
• Техническое обслуживание

🔬 *Другие высокотехнологичные отрасли:*
• Биотехнологии
• Информационные технологии
• Новые материалы""",
        'en': """🏭 *Types of activities in the "Angren" FEZ territory*

The main direction of activity of economic entities of "Angren" FEZ is defined as the production of a wide range of high-tech products with high added value, competitive on world markets, with efficient use of the production and resource potential of the region included in the free economic zone.

All conditions have been created in the "Angren" FEZ territory for the development of enterprises for deep processing of mineral resources, production of materials based on local raw material base with establishment of close cooperation ties, as well as development of industrial cooperation between enterprises of the free economic zone and throughout the republic.

Based on the concept of organization of "Angren" FEZ and selected criteria, enterprises of the following industries and directions are located in the special zone territory:

🔌 *Electrical and electronics industry:*
• Electrical engineering
• Electronics
• Household appliances

⚙️ *Mechanical engineering and automotive industry:*
• Agricultural machinery
• Construction machinery
• Automotive components

🧪 *Chemical and petrochemical industry:*
• Polymer products
• Plastic products
• Chemical cleaning agents

💊 *Pharmaceutical industry:*
• Medicines
• Medical devices
• Vitamins and supplements

🍎 *Food industry:*
• Deep processing of fruit and vegetable products
• Meat and dairy products
• Canned products

🏗️ *Construction materials industry:*
• Modern construction materials
• Thermal insulation materials
• Decorative materials

⛏️ *Mining industry:*
• Processing of minerals
• Deep processing of mineral raw materials

👞 *Leather and footwear industry:*
• Leather goods
• Footwear
• Bags and accessories

👕 *Light industry:*
• Textiles
• Garments
• Knitwear

🚚 *Logistics and services:*
• Warehouse business
• Transport services
• Maintenance services

🔬 *Other high-tech industries:*
• Biotechnology
• Information technology
• New materials""",
        'zh': """🏭 *"安格伦"经济特区境内的活动类型*

"安格伦"经济特区经济实体的主要活动方向被定义为：高效利用进入自由经济区的地区的生产和资源潜力，生产在世界市场上具有竞争力的高附加值高科技产品。

在"安格伦"经济特区境内，已为发展矿产资源深加工企业、基于本地原材料基地建立紧密合作关系生产材料，以及发展自由经济区企业之间乃至整个共和国的产业合作创造了所有条件。

根据"安格伦"经济特区的组织理念和选定标准，特别区内安置以下行业和方向的企业：

🔌 *电气和电子工业:*
• 电气工程
• 电子产品
• 家用电器

⚙️ *机械工程和汽车工业:*
• 农业机械
• 工程机械
• 汽车零部件

🧪 *化学和石化工业:*
• 聚合物产品
• 塑料制品
• 化学清洁剂

💊 *制药工业:*
• 药品
• 医疗器械
• 维生素和补充剂

🍎 *食品工业:*
• 果蔬产品深加工
• 肉奶制品
• 罐头产品

🏗️ *建筑材料工业:*
• 现代建筑材料
• 隔热材料
• 装饰材料

⛏️ *采矿业:*
• 矿物加工
• 矿产资源深加工

👞 *皮革鞋类工业:*
• 皮革制品
• 鞋类
• 箱包和配饰

👕 *轻工业:*
• 纺织品
• 服装
• 针织品

🚚 *物流和服务:*
• 仓储业务
• 运输服务
• 维修服务

🔬 *其他高科技产业:*
• 生物技术
• 信息技术
• 新材料"""
    },
    
    # ========== YANGI QO'SHILGAN MATNLAR ==========
    'upload_allowed_formats': {
        'uz': """⬆️ Endi hujjat yuklang:

Ruxsat etilgan formatlar:
📕 PDF (.pdf)
📘 Word (.doc, .docx)
📗 Excel (.xls, .xlsx)
🖼️ Rasm (.jpg, .jpeg, .png)
📄 Matn (.txt)

Maksimal hajmi: 20 MB""",
        'ru': """⬆️ Теперь загрузите документ:

Разрешенные форматы:
📕 PDF (.pdf)
📘 Word (.doc, .docx)
📗 Excel (.xls, .xlsx)
🖼️ Изображение (.jpg, .jpeg, .png)
📄 Текст (.txt)

Максимальный размер: 20 MB""",
        'en': """⬆️ Now upload document:

Allowed formats:
📕 PDF (.pdf)
📘 Word (.doc, .docx)
📗 Excel (.xls, .xlsx)
🖼️ Image (.jpg, .jpeg, .png)
📄 Text (.txt)

Maximum size: 20 MB""",
        'zh': """⬆️ 现在上传文件:

允许的格式:
📕 PDF (.pdf)
📘 Word (.doc, .docx)
📗 Excel (.xls, .xlsx)
🖼️ 图片 (.jpg, .jpeg, .png)
📄 文本 (.txt)

最大大小: 20 MB"""
    },
    
    'invalid_format': {
        'uz': "❌ Ruxsat etilmagan fayl formati! Ruxsat etilgan formatlar: PDF, Word, Excel, Rasm, Matn",
        'ru': "❌ Неподдерживаемый формат файла! Разрешенные форматы: PDF, Word, Excel, Изображение, Текст",
        'en': "❌ Unsupported file format! Allowed formats: PDF, Word, Excel, Image, Text",
        'zh': "❌ 不支持的文件格式！允许的格式：PDF、Word、Excel、图片、文本"
    }
}

# ==================== GLOBAL O'ZGARUVCHILAR ====================
user_data = {}
user_states = {}
land_states = {}
DOCUMENT_TYPES = {
    'uz': ["📄 PDF", "📄 Word", "📄 Excel", "📄 Rasm", "📄 Qonunlar", "📄 Shartnoma", "📄 Hisobot", "📄 Boshqa"],
    'ru': ["📄 PDF", "📄 Word", "📄 Excel", "📄 Изображение", "📄 Законы", "📄 Договор", "📄 Отчет", "📄 Другое"],
    'en': ["📄 PDF", "📄 Word", "📄 Excel", "📄 Image", "📄 Laws", "📄 Contract", "📄 Report", "📄 Other"],
    'zh': ["📄 PDF", "📄 Word", "📄 Excel", "📄 图片", "📄 法律文件", "📄 合同", "📄 报告", "📄 其他"]
}
BLOCK_CODES = {
    'uz': ["🏭 Angren-1", "🏭 Angren-2", "🏭 Aqcha", "🏭 Ohangaron"],
    'ru': ["🏭 Angren-1", "🏭 Angren-2", "🏭 Aqcha", "🏭 Ohangaron"],
    'en': ["🏭 Angren-1", "🏭 Angren-2", "🏭 Aqcha", "🏭 Ohangaron"],
    'zh': ["🏭 Angren-1区", "🏭 Angren-2区", "🏭 Aqcha区", "🏭 Ohangaron区"]
}

# ==================== RUXSAT ETILGAN FAYL FORMATLARI ====================
ALLOWED_FILE_TYPES = {
    'pdf': ['application/pdf'],
    'doc': ['application/msword'],
    'docx': ['application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
    'xls': ['application/vnd.ms-excel'],
    'xlsx': ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'],
    'jpg': ['image/jpeg', 'image/jpg'],
    'jpeg': ['image/jpeg'],
    'png': ['image/png'],
    'txt': ['text/plain']
}

def is_allowed_file_type(mime_type, file_name):
    """
    Fayl formati ruxsat etilganligini tekshirish
    """
    extension = file_name.split('.')[-1].lower() if '.' in file_name else ''
    
    for ext, mime_list in ALLOWED_FILE_TYPES.items():
        if mime_type in mime_list or extension == ext:
            return ext, mime_type
    
    return None, None

# ==================== FUNKSIYALAR ====================
def get_user_lang(user_id):
    return user_data.get(user_id, {}).get('language', 'uz')

def get_text(key, user_id):
    lang = get_user_lang(user_id)
    return TEXTS.get(key, {}).get(lang, TEXTS.get(key, {}).get('uz', ''))

# ==================== HUJJATLAR FUNKSIYALARI ====================
def load_documents():
    if os.path.exists(DOCUMENTS_DB):
        try:
            with open(DOCUMENTS_DB, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_documents(docs):
    with open(DOCUMENTS_DB, 'w', encoding='utf-8') as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)

def add_document(doc_id, doc_info):
    docs = load_documents()
    docs[doc_id] = doc_info
    save_documents(docs)

def delete_document(doc_id):
    docs = load_documents()
    if doc_id in docs:
        file_path = docs[doc_id].get('file_path')
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.info(f"Fayl o'chirildi: {file_path}")
            except Exception as e:
                logger.error(f"Fayl o'chirishda xatolik: {e}")
        del docs[doc_id]
        save_documents(docs)
        return True
    return False

def get_documents_for_language(lang='uz'):
    docs = load_documents()
    filtered_docs = {}
    for doc_id, doc_info in docs.items():
        if doc_info.get('language') == lang:
            filtered_docs[doc_id] = doc_info
    return filtered_docs

# ==================== ADMIN TEKSHIRISH ====================
def is_admin(user_id):
    return user_id in ADMIN_IDS

def show_admin_menu(user_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton(get_text('doc_upload', user_id))
    btn2 = types.KeyboardButton(get_text('doc_list', user_id))
    btn3 = types.KeyboardButton(get_text('delete_doc', user_id))
    btn4 = types.KeyboardButton(get_text('add_land_area', user_id))
    btn5 = types.KeyboardButton(get_text('land_list', user_id))
    btn6 = types.KeyboardButton(get_text('land_delete', user_id))
    btn7 = types.KeyboardButton(get_text('back_main', user_id))
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7)
    return markup

# ==================== ASOSIY MENYU ====================
@bot.message_handler(commands=['start', 'restart'])
def start_command(message):
    user_id = message.from_user.id
    
    # Barcha user state'larini tozalash
    if user_id in user_data:
        user_data[user_id].pop('ai_history', None)
        user_data[user_id].pop('ai_chat_active', None)
    
    show_language_menu(message)

def show_language_menu(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    for lang_code, lang_name in LANGUAGES.items():
        btn = types.InlineKeyboardButton(lang_name, callback_data=f"lang_{lang_code}")
        markup.add(btn)
    
    welcome_msg = """🏭 *Angren EIZ Official Bot*
🌐 *Iltimos, tilni tanlang / Пожалуйста, выберите язык / Please select language / 请选择语言:*
🇺🇿 O'zbek tili
🇷🇺 Русский язык  
🇬🇧 English
🇨🇳 中文"""
    
    bot.send_message(
        message.chat.id,
        welcome_msg,
        reply_markup=markup,
        parse_mode="Markdown"
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def set_language(call):
    user_id = call.from_user.id
    lang_code = call.data.replace('lang_', '')
    
    if lang_code in LANGUAGES:
        if user_id not in user_data:
            user_data[user_id] = {}
        user_data[user_id]['language'] = lang_code
        
        confirm_texts = {
            'uz': f"✅ Til {LANGUAGES[lang_code]} ga o'zgartirildi!",
            'ru': f"✅ Язык изменен на {LANGUAGES[lang_code]}!",
            'en': f"✅ Language changed to {LANGUAGES[lang_code]}!",
            'zh': f"✅ 语言已更改为 {LANGUAGES[lang_code]}!"
        }
        bot.answer_callback_query(call.id, confirm_texts.get(lang_code, confirm_texts['uz']))
        
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except:
            pass
        
        show_main_menu(call.message, user_id)

def show_main_menu(message, user_id=None):
    if not user_id:
        user_id = message.from_user.id
    
    lang = get_user_lang(user_id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    btn1 = types.KeyboardButton(get_text('menu_lots', user_id))
    btn2 = types.KeyboardButton(get_text('menu_info', user_id))
    btn3 = types.KeyboardButton(get_text('menu_contact', user_id))
    btn4 = types.KeyboardButton(get_text('menu_documents', user_id))
    btn5 = types.KeyboardButton(get_text('menu_language', user_id))
    
    if deepseek_available:
        btn6 = types.KeyboardButton(get_text('menu_ai', user_id))
        markup.add(btn1, btn2, btn3, btn4, btn6, btn5)
    else:
        markup.add(btn1, btn2, btn3, btn4, btn5)
    
    if is_admin(user_id):
        admin_note = {
            'uz': "\n\n👑 *Siz admin sifatida tizimga kirgansiz*",
            'ru': "\n\n👑 *Вы вошли в систему как администратор*",
            'en': "\n\n👑 *You are logged in as administrator*",
            'zh': "\n\n👑 *您以管理员身份登录系统*"
        }
    else:
        admin_note = {'uz': '', 'ru': '', 'en': '', 'zh': ''}
    
    main_texts = {
        'uz': f"""🏭 *Angren EIZ Rasmiy Botiga xush kelibsiz!*
📊 *Mening imkoniyatlarim:*
• 📋 Bo'sh yer maydonlari haqida batafsil ma'lumot
• ℹ️ Angren EIZ faoliyati, vazifalari, investitsiya imkoniyatlari va imtiyozlari
• ☎️ Bog'lanish uchun kontakt ma'lumotlari
• 📁 Rasmiy hujjatlar va shartnomalar
• 🤖 DeepSeek AI yordamida maslahatlar{admin_note.get('uz', '')}
*Savolingiz bormi? To'g'ridan-to'g'ri yozing yoki menyudan tanlang!*""",
        'ru': f"""🏭 *Добро пожаловать в официальный бот Angren EIZ!*
📊 *Мои возможности:*
• 📋 Подробная информация о свободных земельных участках
• ℹ️ Деятельность, задачи, инвестиционные возможности и льготы Angren EIZ
• ☎️ Контактная информация для связи
• 📁 Официальные документы и договоры
• 🤖 Консультации с помощью DeepSeek AI{admin_note.get('ru', '')}
*Есть вопросы? Напишите напрямую или выберите из меню!*""",
        'en': f"""🏭 *Welcome to Angren EIZ Official Bot!*
📊 *My capabilities:*
• 📋 Detailed information about vacant land areas
• ℹ️ Angren EIZ activities, tasks, investment opportunities and benefits
• ☎️ Contact information for communication
• 📁 Official documents and contracts
• 🤖 Consultations with DeepSeek AI{admin_note.get('en', '')}
*Have questions? Write directly or choose from the menu!*""",
        'zh': f"""🏭 *欢迎来到安格伦经济特区官方机器人!*
📊 *我的功能:*
• 📋 关于空地的详细信息
• ℹ️ 安格伦经济特区的活动、任务、投资机会和优惠政策
• ☎️ 联系方式
• 📁 官方文件和合同
• 🤖 通过DeepSeek AI进行咨询{admin_note.get('zh', '')}
*有问题吗？直接写信或从菜单中选择！*"""
    }
    
    bot.send_message(
        message.chat.id if hasattr(message, 'chat') else message,
        main_texts.get(lang, main_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

# ==================== INVESTITSIYA MENYUSINI KO'RSATISH ====================
def show_investment_menu(message, user_id):
    lang = get_user_lang(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = {
        'uz': [
            ("💰 Nima uchun investitsiya kiritish kerak?", "invest_why"),
            ("📋 Biznesni qanday boshlash?", "invest_start"),
            ("📊 Loyihalarni tanlab olish", "invest_selection"),
            ("📝 Biznes-rej talablari", "invest_requirements"),
            ("📋 Qatnashchi tanlash mezonlari", "invest_criteria"),
            ("🚫 Taqiqlangan faoliyat turlari", "invest_prohibited"),
            ("📄 Ro'yxatdan o'tkazish tartibi", "invest_registration"),
            ("🏗️ Yer uchastkalari ajratish", "invest_land"),
            ("🏭 Faoliyat turlari", "invest_activities")
        ],
        'ru': [
            ("💰 Почему стоит инвестировать?", "invest_why"),
            ("📋 Как начать бизнес?", "invest_start"),
            ("📊 Отбор проектов", "invest_selection"),
            ("📝 Требования к бизнес-плану", "invest_requirements"),
            ("📋 Критерии отбора участников", "invest_criteria"),
            ("🚫 Запрещенные виды деятельности", "invest_prohibited"),
            ("📄 Порядок регистрации", "invest_registration"),
            ("🏗️ Выделение земельных участков", "invest_land"),
            ("🏭 Виды деятельности", "invest_activities")
        ],
        'en': [
            ("💰 Why invest?", "invest_why"),
            ("📋 How to start business?", "invest_start"),
            ("📊 Project selection", "invest_selection"),
            ("📝 Business plan requirements", "invest_requirements"),
            ("📋 Participant selection criteria", "invest_criteria"),
            ("🚫 Prohibited activities", "invest_prohibited"),
            ("📄 Registration procedure", "invest_registration"),
            ("🏗️ Land allocation", "invest_land"),
            ("🏭 Activity types", "invest_activities")
        ],
        'zh': [
            ("💰 为什么投资?", "invest_why"),
            ("📋 如何开展业务?", "invest_start"),
            ("📊 项目筛选", "invest_selection"),
            ("📝 商业计划要求", "invest_requirements"),
            ("📋 参与者选择标准", "invest_criteria"),
            ("🚫 禁止活动类型", "invest_prohibited"),
            ("📄 注册程序", "invest_registration"),
            ("🏗️ 土地分配", "invest_land"),
            ("🏭 活动类型", "invest_activities")
        ]
    }
    
    for btn_text, callback_data in buttons.get(lang, buttons['uz']):
        btn = types.InlineKeyboardButton(btn_text, callback_data=callback_data)
        markup.add(btn)
    
    menu_texts = {
        'uz': """💰 *Investitsiya va biznes bo'limi*

Quyidagi mavzulardan birini tanlang:""",
        'ru': """💰 *Раздел Инвестиции и бизнес*

Выберите одну из тем:""",
        'en': """💰 *Investment and business section*

Select one of the topics:""",
        'zh': """💰 *投资与商业部分*

请选择以下主题之一:"""
    }
    
    bot.send_message(
        message.chat.id,
        menu_texts.get(lang, menu_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

# ==================== INVESTITSIYA CALLBACK HANDLERLARI ====================
@bot.callback_query_handler(func=lambda call: call.data.startswith('invest_'))
def handle_investment_callbacks(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    if call.data == "invest_why":
        text_key = 'investment_why'
    elif call.data == "invest_start":
        text_key = 'investment_start'
    elif call.data == "invest_selection":
        text_key = 'investment_selection'
    elif call.data == "invest_requirements":
        text_key = 'business_requirements'
    elif call.data == "invest_criteria":
        text_key = 'participant_criteria'
    elif call.data == "invest_prohibited":
        text_key = 'prohibited_activities'
    elif call.data == "invest_registration":
        text_key = 'registration_procedure'
    elif call.data == "invest_land":
        text_key = 'land_allocation'
    elif call.data == "invest_activities":
        text_key = 'activity_types'
    else:
        bot.answer_callback_query(call.id)
        return
    
    bot.send_message(
        call.message.chat.id,
        TEXTS[text_key].get(lang, TEXTS[text_key]['uz']),
        parse_mode="Markdown"
    )
    bot.answer_callback_query(call.id)

# ==================== MA'LUMOT MENYUSI ====================
def show_info_menu(message, user_id):
    lang = get_user_lang(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    btn_tasks = types.InlineKeyboardButton(get_text('menu_tasks', user_id), callback_data="info_tasks")
    btn_investment = types.InlineKeyboardButton(get_text('menu_investment', user_id), callback_data="info_investment")
    btn_benefits = types.InlineKeyboardButton(get_text('menu_benefits', user_id), callback_data="info_benefits")
    btn_utility = types.InlineKeyboardButton(get_text('menu_utility_prices', user_id), callback_data="info_utility_prices")
    btn_infra = types.InlineKeyboardButton(get_text('menu_infrastructure', user_id), callback_data="info_infrastructure")
    
    markup.add(btn_tasks, btn_investment, btn_benefits, btn_utility, btn_infra)
    
    info_texts = {
        'uz': "*ℹ️ Ma'lumot Bo'limi*\n\nKerakli ma'lumotni tanlang:",
        'ru': "*ℹ️ Раздел Информация*\n\nВыберите нужную информацию:",
        'en': "*ℹ️ Information Section*\n\nSelect the required information:",
        'zh': "*ℹ️ 信息部分*\n\n选择所需信息:"
    }
    
    bot.send_message(
        message.chat.id,
        info_texts.get(lang, info_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

# ==================== HUJJATLAR BO'LIMI ====================
def show_documents_menu(message, user_id):
    lang = get_user_lang(user_id)
    
    if is_admin(user_id):
        markup = show_admin_menu(user_id)
        
        menu_texts = {
            'uz': """👑 *Admin: Hujjatlar Bo'limi*
Bu yerda hujjatlarni boshqarishingiz mumkin:
📤 *Hujjat yuklash* - Yangi PDF hujjat qo'shish
📋 *Hujjatlar ro'yxati* - Mavjud hujjatlarni ko'rish
🗑️ *Hujjatni o'chirish* - Hujjatni o'chirish
Faqat siz (admin) hujjat yuklash ve o'chirishingiz mumkin.""",
            'ru': """👑 *Админ: Раздел Документы*
Здесь вы можете управлять документами:
📤 *Загрузить документ* - Добавить новый PDF документ
📋 *Список документов* - Просмотр доступных документов
🗑️ *Удалить документ* - Удалить документ
Только вы (админ) можете загружать и удалять документы.""",
            'en': """👑 *Admin: Documents Section*
Here you can manage documents:
📤 *Upload document* - Add new PDF document
📋 *Documents list* - View available documents
🗑️ *Delete document* - Delete document
Only you (admin) can upload and delete documents.""",
            'zh': """👑 *管理员: 文件部分*
在这里您可以管理文件:
📤 *上传文件* - 添加新的PDF文件
📋 *文件列表* - 查看可用文件
🗑️ *删除文件* - 删除文件
只有您(管理员)可以上传和删除文件。"""
        }
    else:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        btn1 = types.KeyboardButton(get_text('doc_list', user_id))
        btn2 = types.KeyboardButton(get_text('back_main', user_id))
        markup.add(btn1, btn2)
        
        menu_texts = {
            'uz': """📁 *Hujjatlar Bo'limi*
Bu yerda Angren EIZ ga tegishli barcha rasmiy hujjatlarni topasiz.
📋 *Hujjatlar ro'yxati* - Mavjud hujjatlarni ko'rish
Hujjatlarni faqat admin yuklay ve o'chira oladi.""",
            'ru': """📁 *Раздел Документы*
Здесь вы найдете все официальные документы, связанные с Angren EIZ.
📋 *Список документов* - Просмотр доступных документов
Документы может загружать и удалять только админ.""",
            'en': """📁 *Documents Section*
Here you will find all official documents related to Angren EIZ.
📋 *Documents list* - View available documents
Only admin can upload and delete documents.""",
            'zh': """📁 *文件部分*
在这里您会找到所有与安格伦经济特区相关的官方文件。
📋 *文件列表* - 查看可用文件
只有管理员可以上传和删除文件。"""
        }
    
    bot.send_message(
        message.chat.id,
        menu_texts.get(lang, menu_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

def show_documents_list(message, user_id):
    lang = get_user_lang(user_id)
    documents = get_documents_for_language(lang)
    
    if not documents:
        bot.send_message(message.chat.id, get_text('no_docs', user_id))
        return
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    for doc_id, doc_info in documents.items():
        doc_name = doc_info.get('name', 'Nomsiz')
        ext = doc_info.get('file_extension', '').lower()
        
        # Fayl turiga qarab ikonka
        file_icons = {
            'pdf': '📕',
            'doc': '📘', 'docx': '📘',
            'xls': '📗', 'xlsx': '📗',
            'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️',
            'txt': '📄'
        }
        icon = file_icons.get(ext, '📄')
        
        btn_text = f"{icon} {doc_name}"
        if len(btn_text) > 28:
            btn_text = btn_text[:25] + "..."
        
        btn = types.InlineKeyboardButton(btn_text, callback_data=f"view_doc_{doc_id}")
        markup.add(btn)
    
    if is_admin(user_id):
        delete_btn = types.InlineKeyboardButton(get_text('delete_doc', user_id), callback_data="delete_docs_menu")
        markup.add(delete_btn)
    
    list_texts = {
        'uz': f"""📁 *Hujjatlar Ro'yxati* ({len(documents)} ta)
Quyidagi hujjatlardan birini tanlang:

📕 PDF • 📘 Word • 📗 Excel • 🖼️ Rasm • 📄 Matn""",
        'ru': f"""📁 *Список Документов* ({len(documents)})
Выберите один из документов:

📕 PDF • 📘 Word • 📗 Excel • 🖼️ Изображение • 📄 Текст""",
        'en': f"""📁 *Documents List* ({len(documents)})
Select one of the documents:

📕 PDF • 📘 Word • 📗 Excel • 🖼️ Image • 📄 Text""",
        'zh': f"""📁 *文件列表* ({len(documents)}个)
请选择以下文件之一:

📕 PDF • 📘 Word • 📗 Excel • 🖼️ 图片 • 📄 文本"""
    }
    
    bot.send_message(
        message.chat.id,
        list_texts.get(lang, list_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

# ==================== HUJJATNI O'CHIRISH MENYUSI ====================
def show_delete_documents_menu(message, user_id):
    if not is_admin(user_id):
        bot.send_message(message.chat.id, get_text('not_admin', user_id))
        return
    
    lang = get_user_lang(user_id)
    documents = get_documents_for_language(lang)
    
    if not documents:
        bot.send_message(message.chat.id, get_text('no_docs', user_id))
        return
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    for doc_id, doc_info in documents.items():
        doc_name = doc_info.get('name', 'Nomsiz')
        btn_text = f"🗑️ {doc_name}"
        if len(btn_text) > 30:
            btn_text = btn_text[:27] + "..."
        
        btn = types.InlineKeyboardButton(btn_text, callback_data=f"delete_doc_{doc_id}")
        markup.add(btn)
    
    back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_docs")
    markup.add(back_btn)
    
    delete_texts = {
        'uz': f"""🗑️ *Hujjatni O'chirish* ({len(documents)} ta)
O'chirmoqchi bo'lgan hujjatni tanlang:
⚠️ *Diqqat:* O'chirilgan hujjatni tiklab bo'lmaydi!""",
        'ru': f"""🗑️ *Удалить Документ* ({len(documents)})
Выберите документ для удаления:
⚠️ *Внимание:* Удаленный документ нельзя восстановить!""",
        'en': f"""🗑️ *Delete Document* ({len(documents)})
Select document to delete:
⚠️ *Warning:* Deleted document cannot be recovered!""",
        'zh': f"""🗑️ *删除文件* ({len(documents)}个)
选择要删除的文件:
⚠️ *注意:* 已删除的文件无法恢复!"""
    }
    
    bot.send_message(
        message.chat.id,
        delete_texts.get(lang, delete_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

def confirm_delete_document(call, doc_id):
    user_id = call.from_user.id
    
    if not is_admin(user_id):
        bot.answer_callback_query(call.id, get_text('not_admin', user_id))
        return
    
    documents = load_documents()
    
    if doc_id not in documents:
        bot.answer_callback_query(call.id, "❌ Hujjat topilmadi!")
        return
    
    doc_info = documents[doc_id]
    doc_name = doc_info.get('name', 'Nomsiz hujjat')
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    confirm_btn = types.InlineKeyboardButton("✅ Ha, o'chirish", callback_data=f"confirm_delete_{doc_id}")
    cancel_btn = types.InlineKeyboardButton("❌ Bekor qilish", callback_data="cancel_delete")
    
    markup.add(confirm_btn, cancel_btn)
    
    lang = get_user_lang(user_id)
    
    confirm_texts = {
        'uz': f"""⚠️ *Hujjatni o'chirishni tasdiqlaysizmi?*
📄 *Hujjat nomi:* {doc_name}
📁 *Turi:* {doc_info.get('type_name', 'Noma\'lum')}
📏 *Hajmi:* {doc_info.get('file_size', 0) // 1024} KB
👤 Yuklagan: {doc_info.get('uploader_name', 'Admin')}
📅 *Yuklangan sana:* {doc_info.get('upload_date', 'Noma\'lum')}
Bu amalni orqaga qaytarib bo'lmaydi!""",
        'ru': f"""⚠️ *Подтверждаете удаление документа?*
📄 *Название:* {doc_name}
📁 *Тип:* {doc_info.get('type_name', 'Неизвестно')}
📏 *Размер:* {doc_info.get('file_size', 0) // 1024} KB
👤 Загрузил: {doc_info.get('uploader_name', 'Админ')}
📅 *Дата загрузки:* {doc_info.get('upload_date', 'Неизвестно')}
Это действие нельзя отменить!""",
        'en': f"""⚠️ *Confirm document deletion?*
📄 *Document name:* {doc_name}
📁 *Type:* {doc_info.get('type_name', 'Unknown')}
📏 *Size:* {doc_info.get('file_size', 0) // 1024} KB
👤 Uploaded by: {doc_info.get('uploader_name', 'Admin')}
📅 *Upload date:* {doc_info.get('upload_date', 'Unknown')}
This action cannot be undone!""",
        'zh': f"""⚠️ *确认删除文件?*
📄 *文件名:* {doc_name}
📁 *类型:* {doc_info.get('type_name', '未知')}
📏 *大小:* {doc_info.get('file_size', 0) // 1024} KB
👤 上传者: {doc_info.get('uploader_name', '管理员')}
📅 *上传日期:* {doc_info.get('upload_date', '未知')}
此操作无法撤销!"""
    }
    
    bot.send_message(
        call.message.chat.id,
        confirm_texts.get(lang, confirm_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )
    
    bot.answer_callback_query(call.id)

# ==================== ADMIN HUJJAT YUKLASH ====================
def start_document_upload(message, user_id):
    if not is_admin(user_id):
        bot.send_message(message.chat.id, get_text('not_admin', user_id))
        return
    
    user_states[user_id] = {
        'uploading': True,
        'step': 'select_type',
        'doc_data': {
            'language': get_user_lang(user_id),
            'uploaded_by': user_id,
            'upload_date': datetime.now().isoformat(),
            'uploader_name': message.from_user.first_name
        }
    }
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    doc_types = DOCUMENT_TYPES.get(get_user_lang(user_id), DOCUMENT_TYPES['uz'])
    
    for doc_type in doc_types:
        markup.add(types.KeyboardButton(doc_type))
    
    cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
    markup.add(cancel_btn)
    
    bot.send_message(
        message.chat.id,
        get_text('select_doc_type', user_id),
        reply_markup=markup
    )

# ==================== PDF YUKLASH HANDLERI ====================
@bot.message_handler(content_types=['document'])
def handle_document_upload(message):
    user_id = message.from_user.id
    
    if not is_admin(user_id):
        bot.reply_to(message, get_text('not_admin', user_id))
        return
    
    if user_id not in user_states or not user_states[user_id].get('uploading', False):
        bot.reply_to(message, "❌ Hujjat yuklashni boshlash uchun avval 📤 tugmasini bosing!")
        return
    
    state = user_states[user_id]
    
    if state['step'] == 'wait_for_file':
        if message.document:
            # Fayl formatini tekshirish
            mime_type = message.document.mime_type
            file_name = message.document.file_name or "file"
            
            ext, mime = is_allowed_file_type(mime_type, file_name)
            
            if not ext:
                allowed_exts = ", ".join(ALLOWED_FILE_TYPES.keys())
                bot.reply_to(message, f"❌ Ruxsat etilmagan fayl formati! Ruxsat etilgan formatlar: {allowed_exts}")
                return
            
            try:
                file_info = bot.get_file(message.document.file_id)
                downloaded_file = bot.download_file(file_info.file_path)
                
                # Xavfsiz fayl nomi
                original_name = message.document.file_name
                safe_name = ''.join(c for c in original_name if c.isalnum() or c in ' .-_()').rstrip()
                file_hash = hashlib.md5(f"{user_id}_{time.time()}".encode()).hexdigest()[:8]
                file_name = f"{file_hash}_{safe_name}"
                file_path = os.path.join(DOCUMENTS_DIR, file_name)
                
                # Faylni saqlash
                with open(file_path, 'wb') as f:
                    f.write(downloaded_file)
                
                # Fayl ma'lumotlarini saqlash
                state['doc_data']['file_path'] = file_path
                state['doc_data']['file_name'] = original_name
                state['doc_data']['file_size'] = message.document.file_size
                state['doc_data']['file_extension'] = ext
                state['doc_data']['mime_type'] = mime
                
                state['step'] = 'enter_name'
                
                markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
                cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
                markup.add(cancel_btn)
                
                file_type_icons = {
                    'pdf': '📕',
                    'doc': '📘',
                    'docx': '📘',
                    'xls': '📗',
                    'xlsx': '📗',
                    'jpg': '🖼️',
                    'jpeg': '🖼️',
                    'png': '🖼️',
                    'txt': '📄'
                }
                
                icon = file_type_icons.get(ext, '📄')
                
                bot.send_message(
                    message.chat.id,
                    f"{icon} {original_name} fayli muvaffaqiyatli yuklandi!\n\n{get_text('enter_doc_name', user_id)}",
                    reply_markup=markup
                )
                
            except Exception as e:
                logger.error(f"Fayl yuklashda xatolik: {e}")
                bot.reply_to(message, get_text('upload_error', user_id))
                user_states.pop(user_id, None)
        else:
            bot.reply_to(message, "❌ Iltimos, hujjat yuklang!")
    else:
        bot.reply_to(message, "❌ Hujjat yuklashni boshlash uchun avval 📤 tugmasini bosing!")

# ==================== YUKLASH HOLATINI BOSHQARISH ====================
def handle_upload_state(message, user_id):
    if not is_admin(user_id):
        bot.send_message(message.chat.id, get_text('not_admin', user_id))
        user_states.pop(user_id, None)
        return
    
    state = user_states[user_id]
    step = state['step']
    doc_data = state['doc_data']
    
    if message.text == get_text('cancel_upload', user_id):
        user_states.pop(user_id)
        bot.send_message(message.chat.id, get_text('upload_cancelled', user_id))
        show_documents_menu(message, user_id)
        return
    
    if step == 'select_type':
        lang = get_user_lang(user_id)
        doc_types = DOCUMENT_TYPES.get(lang, DOCUMENT_TYPES['uz'])
        
        if message.text in doc_types:
            doc_data['type_name'] = message.text
            doc_data['type_id'] = doc_types.index(message.text)
            
            state['step'] = 'wait_for_file'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('upload_allowed_formats', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, menyudan turini tanlang!")
    
    elif step == 'enter_name':
        if message.text and len(message.text.strip()) > 0:
            doc_data['name'] = message.text.strip()
            state['step'] = 'enter_desc'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('enter_doc_desc', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, hujjat nomini kiriting!")
    
    elif step == 'enter_desc':
        if message.text and len(message.text.strip()) > 0:
            doc_data['description'] = message.text.strip()
            
            doc_id = str(len(load_documents()) + 1)
            add_document(doc_id, doc_data)
            
            # Fayl turiga qarab ikonka
            ext = doc_data.get('file_extension', '').lower()
            file_icons = {
                'pdf': '📕',
                'doc': '📘', 'docx': '📘',
                'xls': '📗', 'xlsx': '📗',
                'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️',
                'txt': '📄'
            }
            icon = file_icons.get(ext, '📄')
            
            success_texts = {
                'uz': f"""✅ {icon} *Hujjat muvaffaqiyatli yuklandi!*

📄 *Nomi:* {doc_data['name']}
📁 *Turi:* {doc_data['type_name']}
💾 *Format:* {doc_data['file_extension'].upper()}
📏 *Hajmi:* {doc_data['file_size'] // 1024} KB
👤 *Yuklagan:* {doc_data['uploader_name']}
📅 *Sana:* {datetime.now().strftime('%d.%m.%Y %H:%M')}

Hujjat foydalanuvchilar uchun mavjud.""",
                'ru': f"""✅ {icon} *Документ успешно загружен!*

📄 *Название:* {doc_data['name']}
📁 *Тип:* {doc_data['type_name']}
💾 *Формат:* {doc_data['file_extension'].upper()}
📏 *Размер:* {doc_data['file_size'] // 1024} KB
👤 *Загрузил:* {doc_data['uploader_name']}
📅 *Дата:* {datetime.now().strftime('%d.%m.%Y %H:%M')}

Документ доступен для пользователей.""",
                'en': f"""✅ {icon} *Document uploaded successfully!*

📄 *Name:* {doc_data['name']}
📁 *Type:* {doc_data['type_name']}
💾 *Format:* {doc_data['file_extension'].upper()}
📏 *Size:* {doc_data['file_size'] // 1024} KB
👤 *Uploaded by:* {doc_data['uploader_name']}
📅 *Date:* {datetime.now().strftime('%d.%m.%Y %H:%M')}

Document is available for users.""",
                'zh': f"""✅ {icon} *文件上传成功!*

📄 *名称:* {doc_data['name']}
📁 *类型:* {doc_data['type_name']}
💾 *格式:* {doc_data['file_extension'].upper()}
📏 *大小:* {doc_data['file_size'] // 1024} KB
👤 *上传者:* {doc_data['uploader_name']}
📅 *日期:* {datetime.now().strftime('%Y年%m月%d日 %H:%M')}

文件已对用户可用。"""
            }
            
            bot.send_message(
                message.chat.id,
                success_texts.get(get_user_lang(user_id), success_texts['uz']),
                reply_markup=show_admin_menu(user_id),
                parse_mode="Markdown"
            )
            user_states.pop(user_id)
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, hujjat tavsifini kiriting!")

# ==================== YER MAYDONLARI FUNKSIYALARI ====================
def init_db():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS land_areas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                block_code TEXT NOT NULL,
                area_name TEXT NOT NULL,
                area_size REAL,
                coordinates TEXT,
                description TEXT,
                investment_required TEXT,
                contact_person TEXT,
                photo_path TEXT,
                status TEXT DEFAULT 'available',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
        logger.info("✅ SQLite DB muvaffaqiyatli ishga tushurildi.")
        
        # Test uchun bir nechta maydon qo'shish (agar bo'sh bo'lsa)
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM land_areas")
        count = cursor.fetchone()[0]
        
        if count == 0:
            logger.info("⚠️ Bazada maydonlar yo'q. Test maydonlari qo'shilyapti...")
            test_areas = [
                ("🏭 Angren-1", "A1-01", 5.2, "41.0256, 70.1432", "Charm-poyabzal ishlab chiqarish uchun maydon", "500,000 USD", "Xurshid Xasanov"),
                ("🏭 Angren-1", "A1-02", 8.7, "41.0265, 70.1445", "Farmatsevtika zavodi uchun maydon", "1,200,000 USD", "Dilnoza Yusupova"),
                ("🏭 Angren-2", "A2-01", 12.5, "41.0278, 70.1467", "Yengil sanoat korxonasi uchun maydon", "800,000 USD", "Aziz Karimov"),
                ("🏭 Aqcha", "AQ-01", 3.8, "41.0291, 70.1489", "Kichik biznes loyihasi uchun maydon", "150,000 USD", "Malika Sodiqova"),
                ("🏭 Ohangaron", "OH-01", 15.3, "41.0304, 70.1512", "Qurilish materiallari ishlab chiqarish uchun maydon", "2,500,000 USD", "Rustam Qodirov")
            ]
            
            for area in test_areas:
                cursor.execute('''
                    INSERT INTO land_areas (block_code, area_name, area_size, coordinates, description, investment_required, contact_person)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', area)
            
            conn.commit()
            logger.info(f"✅ {len(test_areas)} ta test maydoni qo'shildi.")
        
        conn.close()
    except Exception as e:
        logger.error(f"❌ SQLite DB ishga tushirishda xatolik: {e}")

def get_land_areas(block_code=None, status='available'):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        if block_code:
            cursor.execute('''
                SELECT * FROM land_areas 
                WHERE block_code = ? AND status = ?
                ORDER BY created_at DESC
            ''', (block_code, status))
        else:
            cursor.execute('''
                SELECT * FROM land_areas 
                WHERE status = ?
                ORDER BY block_code, created_at DESC
            ''', (status,))
        
        areas = cursor.fetchall()
        conn.close()
        
        result = []
        for area in areas:
            result.append({
                'id': area[0],
                'block_code': area[1],
                'area_name': area[2],
                'area_size': area[3],
                'coordinates': area[4],
                'description': area[5],
                'investment_required': area[6],
                'contact_person': area[7],
                'photo_path': area[8],
                'status': area[9],
                'created_at': area[10]
            })
        return result
    except Exception as e:
        logger.error(f"Bazadan ma'lumot olishda xatolik: {e}")
        return []

def get_land_area_by_id(area_id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM land_areas WHERE id = ?', (area_id,))
        area = cursor.fetchone()
        conn.close()
        
        if area:
            return {
                'id': area[0],
                'block_code': area[1],
                'area_name': area[2],
                'area_size': area[3],
                'coordinates': area[4],
                'description': area[5],
                'investment_required': area[6],
                'contact_person': area[7],
                'photo_path': area[8],
                'status': area[9],
                'created_at': area[10]
            }
        return None
    except Exception as e:
        logger.error(f"Maydon ma'lumotini olishda xatolik: {e}")
        return None

def add_land_area(area_data):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO land_areas (block_code, area_name, area_size, coordinates, description,
                                    investment_required, contact_person, photo_path, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            area_data.get('block_code', ''),
            area_data.get('area_name', ''),
            area_data.get('area_size', 0),
            area_data.get('coordinates', ''),
            area_data.get('description', ''),
            area_data.get('investment_required', ''),
            area_data.get('contact_person', ''),
            area_data.get('photo_path', None),
            area_data.get('status', 'available'),
            datetime.now().isoformat()
        ))
        area_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return area_id
    except Exception as e:
        logger.error(f"Maydon qo'shishda xatolik: {e}")
        return None

def delete_land_area(area_id):
    try:
        area = get_land_area_by_id(area_id)
        if area and area['photo_path']:
            if isinstance(area['photo_path'], str) and os.path.exists(area['photo_path']):
                try:
                    os.remove(area['photo_path'])
                    logger.info(f"Maydon rasmi o'chirildi: {area['photo_path']}")
                except Exception as e:
                    logger.warning(f"Rasmni o'chirishda xatolik: {e}")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM land_areas WHERE id = ?', (area_id,))
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()

        return rows_affected > 0
    except Exception as e:
        logger.error(f"Maydon o'chirishda xatolik: {e}")
        return False

# ==================== BO'SH YER MAYDONLARI QO'SHISH ====================
def start_land_area_upload(message, user_id):
    if not is_admin(user_id):
        bot.send_message(message.chat.id, get_text('not_admin', user_id))
        return
    
    if user_id in user_states:
        user_states.pop(user_id)
    
    lang = get_user_lang(user_id)
    
    land_states[user_id] = {
        'uploading': True,
        'step': 'select_block',
        'area_data': {}
    }
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    block_codes = BLOCK_CODES.get(lang, BLOCK_CODES['uz'])
    
    for code in block_codes:
        markup.add(types.KeyboardButton(code))
    
    cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
    markup.add(cancel_btn)
    
    bot.send_message(
        message.chat.id,
        get_text('land_block_code', user_id),
        reply_markup=markup
    )

def handle_land_area_upload_state(message, user_id):
    if not is_admin(user_id) or user_id not in land_states or not land_states[user_id].get('uploading', False):
        return
    
    state = land_states[user_id]
    step = state['step']
    area_data = state['area_data']
    
    if message.text == get_text('cancel_upload', user_id):
        land_states.pop(user_id)
        bot.send_message(message.chat.id, get_text('upload_cancelled', user_id))
        show_main_menu(message, user_id)
        return
    
    if step == 'select_block':
        lang = get_user_lang(user_id)
        block_codes = BLOCK_CODES.get(lang, BLOCK_CODES['uz'])
        
        if message.text in block_codes:
            area_data['block_code'] = message.text
            state['step'] = 'enter_name'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_area_name', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, blok kodini menyudan tanlang!")
    
    elif step == 'enter_name':
        if message.text and len(message.text.strip()) > 0:
            area_data['area_name'] = message.text.strip()
            state['step'] = 'enter_size'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_area_size', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, maydon nomini kiriting!")
    
    elif step == 'enter_size':
        try:
            size = float(message.text.replace(',', '.'))
            if size <= 0:
                bot.send_message(message.chat.id, "❌ Hajm 0 dan katta bo'lishi kerak!")
                return
            
            area_data['area_size'] = size
            state['step'] = 'enter_coordinates'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_coordinates', user_id),
                reply_markup=markup
            )
        except ValueError:
            bot.send_message(message.chat.id, "❌ Iltimos, faqat raqam kiriting (masalan: 10.5)!")
    
    elif step == 'enter_coordinates':
        if message.text and len(message.text.strip()) > 0:
            area_data['coordinates'] = message.text.strip()
            state['step'] = 'enter_description'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_description', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, koordinatalarni kiriting!")
    
    elif step == 'enter_description':
        if message.text and len(message.text.strip()) > 0:
            area_data['description'] = message.text.strip()
            state['step'] = 'enter_investment'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_investment', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, maydon tavsifini kiriting!")
    
    elif step == 'enter_investment':
        if message.text and len(message.text.strip()) > 0:
            area_data['investment_required'] = message.text.strip()
            state['step'] = 'enter_contact'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            markup.add(cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_contact', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, investitsiya talablarini kiriting!")
    
    elif step == 'enter_contact':
        if message.text and len(message.text.strip()) > 0:
            area_data['contact_person'] = message.text.strip()
            state['step'] = 'upload_photo'
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
            cancel_btn = types.KeyboardButton(get_text('cancel_upload', user_id))
            skip_btn = types.KeyboardButton(get_text('skip_photo', user_id))
            markup.add(skip_btn, cancel_btn)
            
            bot.send_message(
                message.chat.id,
                get_text('land_photo', user_id),
                reply_markup=markup
            )
        else:
            bot.send_message(message.chat.id, "❌ Iltimos, mas'ul shaxsni kiriting!")
    
    elif step == 'upload_photo' and message.text == get_text('skip_photo', user_id):
        # Rasmni o'tkazib yuborish
        area_data['photo_path'] = None
        area_id = add_land_area(area_data)
        
        success_texts = {
            'uz': f"""✅ *Bo'sh yer maydoni muvaffaqiyatli qo'shildi!*
🏗️ *Blok:* {area_data['block_code']}
📝 *Nomi:* {area_data['area_name']}
📏 *Hajmi:* {area_data['area_size']} gektar
📍 *Koordinatalar:* {area_data['coordinates']}
💰 *Investitsiya talablari:* {area_data['investment_required']}
📞 *Mas'ul shaxs:* {area_data['contact_person']}
📊 *Holati:* Mavjud
Maydon ID: {area_id}""",
            'ru': f"""✅ *Свободный участок успешно добавлен!*
🏗️ *Блок:* {area_data['block_code']}
📝 *Название:* {area_data['area_name']}
📏 *Площадь:* {area_data['area_size']} гектар
📍 *Координаты:* {area_data['coordinates']}
💰 *Требования к инвестициям:* {area_data['investment_required']}
📞 *Ответственное лицо:* {area_data['contact_person']}
📊 *Статус:* Доступен
ID участка: {area_id}""",
            'en': f"""✅ *Vacant land area successfully added!*
🏗️ *Block:* {area_data['block_code']}
📝 *Name:* {area_data['area_name']}
📏 *Size:* {area_data['area_size']} hectares
📍 *Coordinates:* {area_data['coordinates']}
💰 *Investment requirements:* {area_data['investment_required']}
📞 *Contact person:* {area_data['contact_person']}
📊 *Status:* Available
Area ID: {area_id}""",
            'zh': f"""✅ *空地添加成功!*
🏗️ *区块:* {area_data['block_code']}
📝 *名称:* {area_data['area_name']}
📏 *大小:* {area_data['area_size']} 公顷
📍 *坐标:* {area_data['coordinates']}
💰 *投资要求:* {area_data['investment_required']}
📞 *联系人:* {area_data['contact_person']}
📊 *状态:* 可用
区域ID: {area_id}"""
        }
        
        bot.send_message(
            message.chat.id,
            success_texts.get(get_user_lang(user_id), success_texts['uz']),
            parse_mode="Markdown"
        )
        
        land_states.pop(user_id)
        show_main_menu(message, user_id)

# ==================== YER MAYDONLARI RO'YXATI VA KO'RISH ====================
def show_land_areas_list(message, user_id):
    lang = get_user_lang(user_id)
    areas = get_land_areas(status='available')
    
    if not areas:
        bot.send_message(message.chat.id, get_text('no_land_areas', user_id))
        return
    
    grouped_areas = {}
    for area in areas:
        if area['block_code'] not in grouped_areas:
            grouped_areas[area['block_code']] = []
        grouped_areas[area['block_code']].append(area)
    
    response_text = {
        'uz': "🏞️ *Mavjud Bo'sh Yer Maydonlari*",
        'ru': "🏞️ *Доступные Свободные Земельные Участки*",
        'en': "🏞️ *Available Vacant Land Areas*",
        'zh': "🏞️ *可用的空地*"
    }
    
    bot.send_message(
        message.chat.id,
        response_text.get(lang, response_text['uz']),
        parse_mode="Markdown"
    )
    
    for block_code, block_areas in grouped_areas.items():
        block_text = f"🏗️ *{block_code}* ({len(block_areas)} ta maydon)"
        bot.send_message(message.chat.id, block_text, parse_mode="Markdown")
        
        block_markup = types.InlineKeyboardMarkup(row_width=2)
        for area in block_areas:
            area_name = area['area_name']
            btn_text = f"🏞️ {area_name} ({area['area_size']} ha)"
            if len(btn_text) > 30:
                btn_text = btn_text[:27] + "..."
            
            btn = types.InlineKeyboardButton(btn_text, callback_data=f"view_area_{area['id']}")
            block_markup.add(btn)
        
        bot.send_message(
            message.chat.id,
            get_text('select_menu', user_id),
            reply_markup=block_markup
        )

# ==================== YER MAYDONINI O'CHIRISH MENYUSI ====================
def show_delete_land_areas_menu(message, user_id):
    if not is_admin(user_id):
        bot.send_message(message.chat.id, get_text('not_admin', user_id))
        return
    
    lang = get_user_lang(user_id)
    areas = get_land_areas(status='available')
    
    if not areas:
        bot.send_message(message.chat.id, get_text('no_land_areas', user_id))
        return
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    for area in areas:
        area_name = area['area_name']
        btn_text = f"🗑️ {area_name} ({area['area_size']} ha)"
        if len(btn_text) > 30:
            btn_text = btn_text[:27] + "..."
        
        btn = types.InlineKeyboardButton(btn_text, callback_data=f"delete_area_{area['id']}")
        markup.add(btn)
    
    back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_admin_land")
    markup.add(back_btn)
    
    delete_texts = {
        'uz': f"""🗑️ *Bo'sh Yer Maydonini O'chirish* ({len(areas)} ta)
O'chirmoqchi bo'lgan maydonni tanlang:
⚠️ *Diqqat:* O'chirilgan maydonni tiklab bo'lmaydi!""",
        'ru': f"""🗑️ *Удаление Свободного Участка* ({len(areas)})
Выберите участок для удаления:
⚠️ *Внимание:* Удаленный участок нельзя восстановить!""",
        'en': f"""🗑️ *Delete Vacant Land Area* ({len(areas)})
Select area to delete:
⚠️ *Warning:* Deleted area cannot be recovered!""",
        'zh': f"""🗑️ *删除空地* ({len(areas)}个)
选择要删除的区域:
⚠️ *注意:* 已删除的区域无法恢复!"""
    }
    
    bot.send_message(
        message.chat.id,
        delete_texts.get(lang, delete_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

def confirm_delete_land_area(call, area_id):
    user_id = call.from_user.id

    if not is_admin(user_id):
        bot.answer_callback_query(call.id, get_text('not_admin', user_id))
        return

    try:
        area_id = int(area_id)
        area = get_land_area_by_id(area_id)

        if not area:
            bot.answer_callback_query(call.id, "❌ Maydon topilmadi!")
            return

        markup = types.InlineKeyboardMarkup(row_width=2)

        lang = get_user_lang(user_id)
        confirm_btn_text = "✅ Ha, o'chirish" if lang == 'uz' else (
            "✅ Да, удалить" if lang == 'ru' else ("✅ Yes, delete" if lang == 'en' else "✅ 是的，删除"))
        cancel_btn_text = "❌ Bekor qilish" if lang == 'uz' else (
            "❌ Отменить" if lang == 'ru' else ("❌ Cancel" if lang == 'en' else "❌ 取消"))

        confirm_btn = types.InlineKeyboardButton(confirm_btn_text, callback_data=f"confirm_delete_area_{area_id}")
        cancel_btn = types.InlineKeyboardButton(cancel_btn_text, callback_data="cancel_delete_area")

        markup.add(confirm_btn, cancel_btn)

        confirm_texts = {
            'uz': f"""⚠️ *Bo'sh yer maydonini o'chirishni tasdiqlaysizmi?*
🏞️ *Maydon nomi:* {area['area_name']}
🏗️ *Blok:* {area['block_code']}
📏 *Hajmi:* {area['area_size']} gektar
📍 *Koordinatalar:* {area['coordinates']}
📝 *Tavsif:* {area['description'][:100]}...
💰 *Investitsiya talablari:* {area['investment_required'][:100]}...
📞 *Mas'ul shaxs:* {area['contact_person']}
📅 *Qo'shilgan sana:* {area['created_at'][:10] if area['created_at'] else 'Noma\'lum'}
Bu amalni orqaga qaytarib bo'lmaydi!""",
            'ru': f"""⚠️ *Подтверждаете удаление свободного участка?*
🏞️ *Название участка:* {area['area_name']}
🏗️ *Блок:* {area['block_code']}
📏 *Площадь:* {area['area_size']} гектар
📍 *Координаты:* {area['coordinates']}
📝 *Описание:* {area['description'][:100]}...
💰 *Требования к инвестициям:* {area['investment_required'][:100]}...
📞 *Ответственное лицо:* {area['contact_person']}
📅 *Дата добавления:* {area['created_at'][:10] if area['created_at'] else 'Неизвестно'}
Это действие нельзя отменить!""",
            'en': f"""⚠️ *Confirm vacant land area deletion?*
🏞️ *Area name:* {area['area_name']}
🏗️ *Block:* {area['block_code']}
📏 *Size:* {area['area_size']} hectares
📍 *Coordinates:* {area['coordinates']}
📝 *Description:* {area['description'][:100]}...
💰 *Investment requirements:* {area['investment_required'][:100]}...
📞 *Contact person:* {area['contact_person']}
📅 *Added date:* {area['created_at'][:10] if area['created_at'] else 'Unknown'}
This action cannot be undone!""",
            'zh': f"""⚠️ *确认删除空地?*
🏞️ *区域名称:* {area['area_name']}
🏗️ *区块:* {area['block_code']}
📏 *大小:* {area['area_size']} 公顷
📍 *坐标:* {area['coordinates']}
📝 *描述:* {area['description'][:100]}...
💰 *投资要求:* {area['investment_required'][:100]}...
📞 *联系人:* {area['contact_person']}
📅 *添加日期:* {area['created_at'][:10] if area['created_at'] else '未知'}
此操作无法撤销!"""
        }

        bot.send_message(
            call.message.chat.id,
            confirm_texts.get(lang, confirm_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )

        bot.answer_callback_query(call.id)

    except ValueError:
        bot.answer_callback_query(call.id, "❌ Noto'g'ri maydon ID!")
    except Exception as e:
        logger.error(f"Maydonni o'chirishni tasdiqlashda xatolik: {e}")
        bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi!")

# ==================== CALBACK HANDLERLAR ====================
@bot.callback_query_handler(func=lambda call: call.data.startswith('block_'))
def handle_block_selection(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    if call.data == "block_angren1":
        block_texts = {
            'uz': """🏭 *Angren-1 Blok*
📍 *Joylashuvi:* Angren shahar, sharqiy hudud
📏 *Umumiy maydoni:* 100 gektar
🏗️ *Loyihalar turi:* Farmatsevtika, oziq-ovqat, charm-poyabzal va yuqori texnologiyali ishlab chiqarish.
Bo'sh yer maydonlarini ko'rish uchun quyidagi tugmani bosing:""",
            'ru': """🏭 *Блок Angren-1*
📍 *Расположение:* г. Ангрен, восточный район
📏 *Общая площадь:* 100 гектаров
🏗️ *Тип проектов:* Фармацевтика, пищевая, кожевенно-обувная и высокотехнологичные производства.
Нажмите кнопку ниже, чтобы просмотреть свободные участки:""",
            'en': """🏭 *Angren-1 Block*
📍 *Location:* Angren city, eastern district
📏 *Total area:* 100 hectares
🏗️ *Project type:* Pharmaceutical, food, leather and footwear and high-tech production.
Click the button below to view vacant land areas:""",
            'zh': """🏭 *安格伦-1区*
📍 *位置:* 安格伦市，东部地区
📏 *总面积:* 100 公顷
🏗️ *项目类型:* 制药、食品、皮革鞋类和先进制造业。
点击下面的按钮查看空地:"""
        }
        
        markup = types.InlineKeyboardMarkup()
        view_btn = types.InlineKeyboardButton("👀 Maydonlarni ko'rish", callback_data="show_angren1_areas")
        markup.add(view_btn)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=block_texts.get(lang, block_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    elif call.data == "block_angren2":
        block_texts = {
            'uz': """🏭 *Angren-2 Blok*
📍 *Joylashuvi:* Angren shahar, sharqiy tuman
📏 *Umumiy maydoni:* 200 gektar
🏗️ *Loyihalar turi:* Yengil sanoat va yig'ish korxonalari.
Bo'sh yer maydonlarini ko'rish uchun quyidagi tugmani bosing:""",
            'ru': """🏭 *Блок Angren-2*
📍 *Расположение:* г. Ангрен, восточный район
📏 *Общая площадь:* 200 гектаров
🏗️ *Тип проектов:* Легкая промышленность и сборочные предприятия
Нажмите кнопку ниже, чтобы просмотреть свободные участки:""",
            'en': """🏭 *Angren-2 Block*
📍 *Location:* Angren city, eastern district
📏 *Total area:* 200 hectares
🏗️ *Project type:* Light industry and assembly enterprises
Click the button below to view vacant land areas:""",
            'zh': """🏭 *安格伦-2区*
📍 *位置:* 安格伦市，东部地区
📏 *总面积:* 200 公顷
🏗️ *项目类型:* 轻工业和装配企业
点击下面的按钮查看空地:"""
        }
        
        markup = types.InlineKeyboardMarkup()
        view_btn = types.InlineKeyboardButton("👀 Maydonlarni ko'rish", callback_data="show_angren2_areas")
        markup.add(view_btn)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=block_texts.get(lang, block_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    elif call.data == "block_aqcha":
        block_texts = {
            'uz': """🏭 *Aqcha Blok*
📍 *Joylashuvi:* Angren shahar, Aqcha hududi
📏 *Umumiy maydoni:* 50 gektar
🏗️ *Loyihalar turi:* Kichik va o'rta biznes loyihalari.
Bo'sh yer maydonlarini ko'rish uchun quyidagi tugmani bosing:""",
            'ru': """🏭 *Блок Акча*
📍 *Расположение:* г. Ангрен, район Акча
📏 *Общая площадь:* 50 гектаров
🏗️ *Тип проектов:* Проекты малого и среднего бизнеса.
Нажмите кнопку ниже, чтобы просмотреть свободные участки:""",
            'en': """🏭 *Aqcha Block*
📍 *Location:* Angren city, Aqcha area
📏 *Total area:* 50 hectares
🏗️ *Project type:* Small and medium business projects.
Click the button below to view vacant land areas:""",
            'zh': """🏭 *阿克恰区*
📍 *位置:* 安格伦市，阿克恰地区
📏 *总面积:* 50 公顷
🏗️ *项目类型:* 中小型商业项目。
点击下面的按钮查看空地:"""
        }
        
        markup = types.InlineKeyboardMarkup()
        view_btn = types.InlineKeyboardButton("👀 Maydonlarni ko'rish", callback_data="show_aqcha_areas")
        markup.add(view_btn)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=block_texts.get(lang, block_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    elif call.data == "block_ohangaron":
        block_texts = {
            'uz': """🏭 *Ohangaron Blok*
📍 *Joylashuvi:* Angren shahar, Ohangaron hududi
📏 *Umumiy maydoni:* 150 gektar
🏗️ *Loyihalar turi:* Og'ir sanoat, qurilish materiallari va tog'-kon sanoati.
Bo'sh yer maydonlarini ko'rish uchun quyidagi tugmani bosing:""",
            'ru': """🏭 *Блок Охангар*
📍 *Расположение:* г. Ангрен, район Охангар
📏 *Общая площадь:* 150 гектаров
🏗️ *Тип проектов:* Тяжелая промышленность, строительные материалы и горнодобывающая промышленность.
Нажмите кнопку ниже, чтобы просмотреть свободные участки:""",
            'en': """🏭 *Ohangaron Block*
📍 *Location:* Angren city, Ohangaron area
📏 *Total area:* 150 hectares
🏗️ *Project type:* Heavy industry, construction materials and mining industry.
Click the button below to view vacant land areas:""",
            'zh': """🏭 *奥汉加尔区*
📍 *位置:* 安格伦市，奥汉加尔地区
📏 *总面积:* 150 公顷
🏗️ *项目类型:* 重工业、建筑材料和采矿业。
点击下面的按钮查看空地:"""
        }
        
        markup = types.InlineKeyboardMarkup()
        view_btn = types.InlineKeyboardButton("👀 Maydonlarni ko'rish", callback_data="show_ohangaron_areas")
        markup.add(view_btn)
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=block_texts.get(lang, block_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('show_'))
def handle_show_areas(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    block_map = {
        'show_angren1_areas': '🏭 Angren-1',
        'show_angren2_areas': '🏭 Angren-2',
        'show_aqcha_areas': '🏭 Aqcha',
        'show_ohangaron_areas': '🏭 Ohangaron'
    }
    
    if call.data in block_map:
        block_code = block_map[call.data]
        areas = get_land_areas(block_code=block_code, status='available')
        
        if not areas:
            no_areas_texts = {
                'uz': f"""🏭 *{block_code} Blok*
📍 *Hozirda mavjud bo'sh yer maydonlari yo'q*
Boshqa bloklarni ko'rish uchun menyudan tanlang.""",
                'ru': f"""🏭 *Блок {block_code}*
📍 *В настоящее время свободных участков нет*
Выберите другой блок из меню.""",
                'en': f"""🏭 *{block_code} Block*
📍 *Currently no vacant land areas available*
Select another block from the menu.""",
                'zh': f"""🏭 *{block_code} 区*
📍 *目前没有可用的空地*
从菜单中选择其他区块。"""
            }
            
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=no_areas_texts.get(lang, no_areas_texts['uz']),
                parse_mode="Markdown"
            )
            return
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        for area in areas:
            area_name = area['area_name']
            btn_text = f"🏞️ {area_name} ({area['area_size']} ha)"
            if len(btn_text) > 30:
                btn_text = btn_text[:27] + "..."
            
            btn = types.InlineKeyboardButton(btn_text, callback_data=f"view_area_{area['id']}")
            markup.add(btn)
        
        back_btn = types.InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_blocks")
        markup.add(back_btn)
        
        block_texts = {
            'uz': f"""🏗️ *{block_code} Blokidagi Bo'sh Yer Maydonlari* ({len(areas)} ta)
Quyidagi maydonlardan birini tanlang:""",
            'ru': f"""🏗️ *Свободные Земельные Участки в Блоке {block_code}* ({len(areas)})
Выберите один из следующих участков:""",
            'en': f"""🏗️ *Vacant Land Areas in {block_code} Block* ({len(areas)})
Select one of the following areas:""",
            'zh': f"""🏗️ *{block_code} 区内的空地* ({len(areas)}个)
请选择以下区域之一:"""
        }
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=block_texts.get(lang, block_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data == "back_to_blocks")
def handle_back_to_blocks(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    block_buttons = {
        'uz': [
            ("🏭 Angren-1", "block_angren1"),
            ("🏭 Angren-2", "block_angren2"),
            ("🏭 Aqcha", "block_aqcha"),
            ("🏭 Ohangaron", "block_ohangaron")
        ],
        'ru': [
            ("🏭 Angren-1", "block_angren1"),
            ("🏭 Angren-2", "block_angren2"),
            ("🏭 Aqcha", "block_aqcha"),
            ("🏭 Ohangaron", "block_ohangaron")
        ],
        'en': [
            ("🏭 Angren-1", "block_angren1"),
            ("🏭 Angren-2", "block_angren2"),
            ("🏭 Aqcha", "block_aqcha"),
            ("🏭 Ohangaron", "block_ohangaron")
        ],
        'zh': [
            ("🏭 Angren-1区", "block_angren1"),
            ("🏭 Angren-2区", "block_angren2"),
            ("🏭 Aqcha区", "block_aqcha"),
            ("🏭 Ohangaron区", "block_ohangaron")
        ]
    }
    
    for btn_text, callback_data in block_buttons.get(lang, block_buttons['uz']):
        btn = types.InlineKeyboardButton(btn_text, callback_data=callback_data)
        markup.add(btn)
    
    menu_texts = {
        'uz': "*📋 Bo'sh yer maydonlari*\n\nLoyihangiz uchun mos blokni tanlang:",
        'ru': "*📋 Свободные земельные участки*\n\nВыберите подходящий блок для вашего проекта:",
        'en': "*📋 Vacant land areas*\n\nSelect the appropriate block for your project:",
        'zh': "*📋 空地*\n\n为您的项目选择合适的区块:"
    }
    
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=menu_texts.get(lang, menu_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith('view_doc_'))
def view_document_callback(call):
    user_id = call.from_user.id
    doc_id = call.data.replace('view_doc_', '')
    documents = load_documents()
    
    if doc_id not in documents:
        bot.answer_callback_query(call.id, "❌ Hujjat topilmadi!")
        return
    
    doc_info = documents[doc_id]
    
    try:
        # Fayl turiga qarab yuborish
        ext = doc_info.get('file_extension', '').lower()
        file_path = doc_info['file_path']
        
        # Fayl turi ikonkasi
        file_icons = {
            'pdf': '📕',
            'doc': '📘', 'docx': '📘',
            'xls': '📗', 'xlsx': '📗',
            'jpg': '🖼️', 'jpeg': '🖼️', 'png': '🖼️',
            'txt': '📄'
        }
        icon = file_icons.get(ext, '📄')
        
        with open(file_path, 'rb') as file:
            caption = f"{icon} *{doc_info.get('name', 'Hujjat')}*\n\n{doc_info.get('description', '')}\n\n💾 Format: {ext.upper()}"
            
            if ext in ['pdf', 'txt']:
                # PDF va text fayllarini document sifatida yuborish
                bot.send_document(
                    call.message.chat.id,
                    file,
                    caption=caption,
                    parse_mode="Markdown"
                )
            elif ext in ['doc', 'docx', 'xls', 'xlsx']:
                # Office fayllarini document sifatida yuborish
                bot.send_document(
                    call.message.chat.id,
                    file,
                    caption=caption,
                    parse_mode="Markdown"
                )
            elif ext in ['jpg', 'jpeg', 'png']:
                # Rasm fayllarini photo sifatida yuborish
                bot.send_photo(
                    call.message.chat.id,
                    file,
                    caption=caption,
                    parse_mode="Markdown"
                )
            else:
                # Boshqa formatlar uchun document sifatida yuborish
                bot.send_document(
                    call.message.chat.id,
                    file,
                    caption=caption,
                    parse_mode="Markdown"
                )
        
        bot.answer_callback_query(call.id, "✅ Hujjat yuklab olish uchun tayyor!")
        
    except Exception as e:
        logger.error(f"Hujjat yuborishda xatolik: {e}")
        bot.answer_callback_query(call.id, "❌ Hujjatni yuborishda xatolik yuz berdi!")

@bot.callback_query_handler(func=lambda call: call.data.startswith('view_area_'))
def view_land_area_callback(call):
    user_id = call.from_user.id
    area_id = int(call.data.replace('view_area_', ''))
    lang = get_user_lang(user_id)
    
    try:
        area = get_land_area_by_id(area_id)
        if not area:
            bot.answer_callback_query(call.id, "❌ Maydon topilmadi!")
            return
        
        status_texts = {
            'available': get_text('status_available', user_id),
            'reserved': get_text('status_reserved', user_id),
            'sold': get_text('status_sold', user_id)
        }
        
        area_texts = {
            'uz': f"""🏞️ *Bo'sh Yer Maydoni*
🏗️ *Blok:* {area['block_code']}
📝 *Nomi:* {area['area_name']}
📏 *Hajmi:* {area['area_size']} gektar
📍 *Koordinatalar:* `{area['coordinates']}`
📝 *Tavsif:* {area['description']}
💰 *Investitsiya talablari:* {area['investment_required']}
📞 *Mas'ul shaxs:* {area['contact_person']}
📊 *Holati:* {status_texts.get(area['status'], area['status'])}
📅 *Qo'shilgan sana:* {area['created_at'][:10] if area['created_at'] else 'Noma\'lum'}
📍 *Google Maps:* https://www.google.com/maps/search/?api=1&query={area['coordinates']}""",
            'ru': f"""🏞️ *Свободный Участок*
🏗️ *Блок:* {area['block_code']}
📝 *Название:* {area['area_name']}
📏 *Площадь:* {area['area_size']} гектар
📍 *Координаты:* `{area['coordinates']}`
📝 *Описание:* {area['description']}
💰 *Требования к инвестициям:* {area['investment_required']}
📞 *Ответственное лицо:* {area['contact_person']}
📊 *Статус:* {status_texts.get(area['status'], area['status'])}
📅 *Дата добавления:* {area['created_at'][:10] if area['created_at'] else 'Неизвестно'}
📍 *Google Maps:* https://www.google.com/maps/search/?api=1&query={area['coordinates']}""",
            'en': f"""🏞️ *Vacant Land Area*
🏗️ *Block:* {area['block_code']}
📝 *Name:* {area['area_name']}
📏 *Size:* {area['area_size']} hectares
📍 *Coordinates:* `{area['coordinates']}`
📝 *Description:* {area['description']}
💰 *Investment requirements:* {area['investment_required']}
📞 *Contact person:* {area['contact_person']}
📊 *Status:* {status_texts.get(area['status'], area['status'])}
📅 *Added date:* {area['created_at'][:10] if area['created_at'] else 'Unknown'}
📍 *Google Maps:* https://www.google.com/maps/search/?api=1&query={area['coordinates']}""",
            'zh': f"""🏞️ *空地*
🏗️ *区块:* {area['block_code']}
📝 *名称:* {area['area_name']}
📏 *大小:* {area['area_size']} 公顷
📍 *坐标:* `{area['coordinates']}`
📝 *描述:* {area['description']}
💰 *投资要求:* {area['investment_required']}
📞 *联系人:* {area['contact_person']}
📊 *状态:* {status_texts.get(area['status'], area['status'])}
📅 *添加日期:* {area['created_at'][:10] if area['created_at'] else '未知'}
📍 *Google Maps:* https://www.google.com/maps/search/?api=1&query={area['coordinates']}"""
        }
        
        if area['photo_path'] and os.path.exists(area['photo_path']):
            try:
                with open(area['photo_path'], 'rb') as photo:
                    bot.send_photo(
                        call.message.chat.id,
                        photo,
                        caption=area_texts.get(lang, area_texts['uz']),
                        parse_mode="Markdown"
                    )
            except Exception as e:
                logger.error(f"Rasm yuborishda xatolik: {e}")
                bot.send_message(
                    call.message.chat.id,
                    area_texts.get(lang, area_texts['uz']),
                    parse_mode="Markdown"
                )
        else:
            bot.send_message(
                call.message.chat.id,
                area_texts.get(lang, area_texts['uz']),
                parse_mode="Markdown"
            )
    except Exception as e:
        logger.error(f"Maydon ma'lumotlarini olishda xatolik: {e}")
        bot.answer_callback_query(call.id, "❌ Maydon ma'lumotlarini olishda xatolik!")
        return
    
    bot.answer_callback_query(call.id)

@bot.message_handler(content_types=['photo'])
def handle_land_area_photo_upload(message):
    user_id = message.from_user.id
    
    if not is_admin(user_id) or user_id not in land_states or land_states[user_id]['step'] != 'upload_photo':
        return
    
    state = land_states[user_id]
    area_data = state['area_data']
    
    try:
        photo = message.photo[-1]
        file_info = bot.get_file(photo.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        file_hash = hashlib.md5(f"{user_id}_{time.time()}".encode()).hexdigest()[:8]
        file_name = f"land_{file_hash}.jpg"
        file_path = os.path.join(LAND_AREAS_DIR, file_name)
        
        with open(file_path, 'wb') as f:
            f.write(downloaded_file)
        
        area_data['photo_path'] = file_path
        
        area_id = add_land_area(area_data)
        
        success_texts = {
            'uz': f"""✅ *Bo'sh yer maydoni muvaffaqiyatli qo'shildi!*
🏗️ *Blok:* {area_data['block_code']}
📝 *Nomi:* {area_data['area_name']}
📏 *Hajmi:* {area_data['area_size']} gektar
📍 *Koordinatalar:* {area_data['coordinates']}
📝 *Tavsif:* {area_data['description'][:100]}...
💰 *Investitsiya talablari:* {area_data['investment_required'][:100]}...
📞 *Mas'ul shaxs:* {area_data['contact_person']}
📊 *Holati:* Mavjud
Maydon ID: {area_id}""",
            'ru': f"""✅ *Свободный участок успешно добавлен!*
🏗️ *Блок:* {area_data['block_code']}
📝 *Название:* {area_data['area_name']}
📏 *Площадь:* {area_data['area_size']} гектар
📍 *Координаты:* {area_data['coordinates']}
📝 *Описание:* {area_data['description'][:100]}...
💰 *Требования к инвестициям:* {area_data['investment_required'][:100]}...
📞 *Ответственное лицо:* {area_data['contact_person']}
📊 *Статус:* Доступен
ID участка: {area_id}""",
            'en': f"""✅ *Vacant land area successfully added!*
🏗️ *Block:* {area_data['block_code']}
📝 *Name:* {area_data['area_name']}
📏 *Size:* {area_data['area_size']} hectares
📍 *Coordinates:* {area_data['coordinates']}
📝 *Description:* {area_data['description'][:100]}...
💰 *Investment requirements:* {area_data['investment_required'][:100]}...
📞 *Contact person:* {area_data['contact_person']}
📊 *Status:* Available
Area ID: {area_id}""",
            'zh': f"""✅ *空地添加成功!*
🏗️ *区块:* {area_data['block_code']}
📝 *名称:* {area_data['area_name']}
📏 *大小:* {area_data['area_size']} 公顷
📍 *坐标:* {area_data['coordinates']}
📝 *描述:* {area_data['description'][:100]}...
💰 *投资要求:* {area_data['investment_required'][:100]}...
📞 *联系人:* {area_data['contact_person']}
📊 *状态:* 可用
区域ID: {area_id}"""
        }
        
        bot.send_message(
            message.chat.id,
            success_texts.get(get_user_lang(user_id), success_texts['uz']),
            parse_mode="Markdown"
        )
        
        land_states.pop(user_id)
        show_main_menu(message, user_id)
        
    except Exception as e:
        logger.error(f"Rasm yuklashda xatolik: {e}")
        bot.reply_to(message, "❌ Rasm yuklashda xatolik!")
        land_states.pop(user_id, None)

# ==================== ADMIN CALBACK HANDLERLAR ====================
@bot.callback_query_handler(func=lambda call: call.data.startswith(
    ('delete_doc_', 'confirm_delete_', 'delete_docs_menu', 'back_to_docs', 'delete_area_',
     'confirm_delete_area_', 'cancel_delete_area', 'back_to_admin_land')))
def handle_admin_callbacks(call):
    user_id = call.from_user.id

    # Hujjatlar uchun callbacklar
    if call.data == "delete_docs_menu":
        show_delete_documents_menu(call.message, user_id)
        bot.answer_callback_query(call.id)

    elif call.data.startswith("delete_doc_"):
        doc_id = call.data.replace("delete_doc_", "")
        confirm_delete_document(call, doc_id)

    elif call.data.startswith("confirm_delete_") and not call.data.startswith("confirm_delete_area_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, get_text('not_admin', user_id))
            return

        doc_id = call.data.replace("confirm_delete_", "")

        if delete_document(doc_id):
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=get_text('delete_success', user_id),
                parse_mode="Markdown"
            )
            time.sleep(2)
            bot.delete_message(call.message.chat.id, call.message.message_id)
            show_documents_menu(call.message, user_id)
        else:
            bot.answer_callback_query(call.id, get_text('delete_error', user_id))

    elif call.data == "cancel_delete":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=get_text('delete_cancelled', user_id),
            parse_mode="Markdown"
        )
        time.sleep(2)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        show_documents_menu(call.message, user_id)

    elif call.data == "back_to_docs":
        bot.delete_message(call.message.chat.id, call.message.message_id)
        show_documents_menu(call.message, user_id)

    # Maydonni o'chirish
    elif call.data.startswith("delete_area_"):
        area_id = call.data.replace("delete_area_", "")
        confirm_delete_land_area(call, area_id)

    elif call.data.startswith("confirm_delete_area_"):
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, get_text('not_admin', user_id))
            return

        try:
            area_id = int(call.data.replace("confirm_delete_area_", ""))

            if delete_land_area(area_id):
                bot.edit_message_text(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=get_text('land_delete_success', user_id),
                    parse_mode="Markdown"
                )
                time.sleep(2)
                bot.delete_message(call.message.chat.id, call.message.message_id)
                show_admin_menu(call.message, user_id)
            else:
                bot.answer_callback_query(call.id, get_text('delete_error', user_id))

        except Exception as e:
            logger.error(f"Maydon o'chirishda xatolik: {e}")
            bot.answer_callback_query(call.id, f"❌ Xatolik: {str(e)[:50]}")

    elif call.data == "cancel_delete_area":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=get_text('delete_cancelled', user_id),
            parse_mode="Markdown"
        )
        time.sleep(2)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        show_delete_land_areas_menu(call.message, user_id)

    elif call.data == "back_to_admin_land":
        bot.delete_message(call.message.chat.id, call.message.message_id)
        show_admin_menu(call.message, user_id)

# ==================== INFRASTRUKTURA HANDLERLARI ====================
@bot.callback_query_handler(func=lambda call: call.data == "info_infrastructure")
def show_infrastructure_menu(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    button_texts = {
        'uz': ["⚡ Elektr ta'minoti", "🔥 Gaz ta'minoti", "🚗 Avtomobil yo'llari", "🚆 Temir yo'llari"],
        'ru': ["⚡ Электроснабжение", "🔥 Газоснабжение", "🚗 Автомобильные дороги", "🚆 Железные дороги"],
        'en': ["⚡ Electricity Supply", "🔥 Gas Supply", "🚗 Roads", "🚆 Railways"],
        'zh': ["⚡ 电力供应", "🔥 天然气供应", "🚗 道路", "🚆 铁路"]
    }
    
    texts = button_texts.get(lang, button_texts['uz'])
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton(texts[0], callback_data="infra_electricity"),
        types.InlineKeyboardButton(texts[1], callback_data="infra_gas"),
        types.InlineKeyboardButton(texts[2], callback_data="infra_roads"),
        types.InlineKeyboardButton(texts[3], callback_data="infra_railway")
    )
    
    bot.send_message(
        call.message.chat.id,
        get_text('menu_infrastructure', user_id),
        reply_markup=markup
    )
    bot.answer_callback_query(call.id)

@bot.callback_query_handler(func=lambda call: call.data.startswith("infra_"))
def show_infrastructure_text(call):
    user_id = call.from_user.id
    bot.send_message(
        call.message.chat.id,
        get_text(call.data, user_id),
        parse_mode="Markdown"
    )
    bot.answer_callback_query(call.id)

# ==================== INFO CALLBACK HANDLERLARI ====================
@bot.callback_query_handler(func=lambda call: call.data.startswith('info_'))
def handle_info_callbacks(call):
    user_id = call.from_user.id
    lang = get_user_lang(user_id)
    
    if call.data == "info_tasks":
        bot.send_message(call.message.chat.id, TEXTS['tasks_info'].get(lang, TEXTS['tasks_info']['uz']), parse_mode="Markdown")
        bot.answer_callback_query(call.id)
    
    elif call.data == "info_investment":
        show_investment_menu(call.message, user_id)
        bot.answer_callback_query(call.id)
    
    elif call.data == "info_benefits":
        bot.send_message(
            call.message.chat.id,
            TEXTS['benefits_info'].get(lang, TEXTS['benefits_info']['uz']),
            parse_mode="Markdown"
        )
        bot.answer_callback_query(call.id)
    
    elif call.data == "info_utility_prices":
        bot.send_message(
            call.message.chat.id,
            TEXTS['utility_prices_info'].get(lang, TEXTS['utility_prices_info']['uz']),
            parse_mode="Markdown"
        )
        bot.answer_callback_query(call.id)
    
    elif call.data == "info_infrastructure":
        button_texts = {
            'uz': ["⚡ Elektr ta'minoti", "🔥 Gaz ta'minoti", "🚗 Avtomobil yo'llari", "🚆 Temir yo'llari"],
            'ru': ["⚡ Электроснабжение", "🔥 Газоснабжение", "🚗 Автомобильные дороги", "🚆 Железные дороги"],
            'en': ["⚡ Electricity Supply", "🔥 Gas Supply", "🚗 Roads", "🚆 Railways"],
            'zh': ["⚡ 电力供应", "🔥 天然气供应", "🚗 道路", "🚆 铁路"]
        }
        
        texts = button_texts.get(lang, button_texts['uz'])
        
        markup = types.InlineKeyboardMarkup(row_width=1)
        markup.add(
            types.InlineKeyboardButton(texts[0], callback_data="infra_electricity"),
            types.InlineKeyboardButton(texts[1], callback_data="infra_gas"),
            types.InlineKeyboardButton(texts[2], callback_data="infra_roads"),
            types.InlineKeyboardButton(texts[3], callback_data="infra_railway")
        )
        
        bot.send_message(
            call.message.chat.id,
            get_text('menu_infrastructure', user_id),
            reply_markup=markup
        )
        bot.answer_callback_query(call.id)

# ==================== AI FUNKSIYALARI ====================
def start_ai_chat(message, user_id):
    if not deepseek_available:
        bot.send_message(message.chat.id, get_text('ai_error', user_id))
        return
    
    if user_id not in user_data:
        user_data[user_id] = {}
    
    lang = get_user_lang(user_id)
    
    user_data[user_id]['ai_history'] = []
    user_data[user_id]['ai_chat_active'] = True
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton(get_text('clear_chat', user_id))
    btn2 = types.KeyboardButton(get_text('back_main', user_id))
    markup.add(btn1, btn2)
    
    start_texts = {
        'uz': """🤖 *AI Maslahatchi*
*Xush kelibsiz!* Men Angren EIZ bo'yicha ma'lumotlarga asoslanib sizning savollaringizga javob beraman.
Suhbatni yakunlash uchun "🔙 Asosiy menyu" ni bosing.
Suhbat tarixini tozalash uchun "🧹 Suhbatni tozalash" ni bosing.""",
        'ru': """🤖 *AI Помощник*
*Добро пожаловать!* Я отвечу на ваши вопросы на основе информации о Angren EIZ.
Нажмите "🔙 Главное меню", чтобы закончить чат.
Нажмите "🧹 Очистить чат", чтобы очистить историю чата.""",
        'en': """🤖 *AI Assistant*
*Welcome!* I will answer your questions based on information about Angren FEZ.
Click "🔙 Main menu" to end the chat.
Click "🧹 Clear chat" to clear the chat history.""",
        'zh': """🤖 *人工智能助手*
*欢迎！* 我将根据安格伦经济特区的信息回答您的问题。
点击"🔙 主菜单"结束聊天。
点击"🧹 清空聊天"清除聊天记录。"""
    }
    
    bot.send_message(
        message.chat.id,
        start_texts.get(lang, start_texts['uz']),
        reply_markup=markup,
        parse_mode="Markdown"
    )

def clear_ai_chat(message, user_id):
    if user_id in user_data and user_data[user_id].get('ai_chat_active'):
        user_data[user_id].pop('ai_history', None)
        user_data[user_id]['ai_chat_active'] = False
        
        clear_texts = {
            'uz': "✅ Suhbat tarixi muvaffaqiyatli tozalandi. Yangi suhbatni boshlashingiz mumkin.",
            'ru': "✅ История чата успешно очищена. Вы можете начать новый чат.",
            'en': "✅ Chat history successfully cleared. You can start a new conversation.",
            'zh': "✅ 聊天记录已成功清除。您可以开始新的对话。"
        }
        bot.send_message(message.chat.id, clear_texts.get(get_user_lang(user_id), clear_texts['uz']))
        start_ai_chat(message, user_id)
    else:
        bot.send_message(message.chat.id, "❌ Siz AI suhbatida emassiz!")

def send_to_deepseek(message, user_id):
    if not deepseek_available:
        bot.send_message(message.chat.id, get_text('ai_error', user_id))
        return
    
    lang = get_user_lang(user_id)
    
    if user_id not in user_data or not user_data[user_id].get('ai_chat_active'):
        try:
            if user_id not in user_data:
                user_data[user_id] = {}
            
            user_data[user_id]['ai_history'] = []
            user_data[user_id]['ai_chat_active'] = True
            
            auto_start_texts = {
                'uz': "🤖 *AI Maslahatchi avtomatik ishga tushirildi.*\n\nEndi savolingizga javob olishingiz mumkin.",
                'ru': "🤖 *AI Помощник запущен автоматически.*\n\nТеперь вы можете получить ответ на ваш вопрос.",
                'en': "🤖 *AI Assistant automatically launched.*\n\nNow you can get an answer to your question.",
                'zh': "🤖 *人工智能助手已自动启动。*\n\n现在您可以获得问题的答案。"
            }
            
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
            markup.add(types.KeyboardButton(get_text('clear_chat', user_id)))
            markup.add(types.KeyboardButton(get_text('back_main', user_id)))
            
            bot.send_message(
                message.chat.id,
                auto_start_texts.get(lang, auto_start_texts['uz']),
                reply_markup=markup,
                parse_mode="Markdown"
            )
            
        except Exception as e:
            logger.error(f"AI chat avtomatik boshlashda xatolik: {e}")
            error_texts = {
                'uz': "🤖 *AI Maslahatchi*\n\nSavolingizni qayta yuboring.",
                'ru': "🤖 *AI Помощник*\n\nПовторите отправку вашего вопроса.",
                'en': "🤖 *AI Assistant*\n\nResend your question.",
                'zh': "🤖 *人工智能助手*\n\n请重新发送您的问题。"
            }
            bot.send_message(
                message.chat.id,
                error_texts.get(lang, error_texts['uz']),
                parse_mode="Markdown"
            )
            return
    
    if 'ai_history' not in user_data[user_id]:
        user_data[user_id]['ai_history'] = []
    
    history = user_data[user_id]['ai_history']
    history.append({"role": "user", "content": message.text})
    
    wait_msg = bot.send_message(message.chat.id, get_text('ai_wait', user_id))
    
    try:
        url = "https://api.deepseek.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        system_messages = {
            'uz': "Siz Angren EIZ bo'yicha mutaxassis yordamchisiz. O'zbek tilida javob bering.",
            'ru': "Вы являетесь помощником-специалистом по Angren EIZ. Отвечайте на русском языке.",
            'en': "You are an expert assistant for Angren FEZ. Respond in English.",
            'zh': "您是安格伦经济特区的专家助手。请用中文回答。"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_messages.get(lang, "You are an assistant.")},
                *history[-6:]
            ],
            "temperature": 0.7,
            "max_tokens": 1500
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code == 200:
            answer = response.json()['choices'][0]['message']['content']
            history.append({"role": "assistant", "content": answer})
            
            if len(history) > 10:
                user_data[user_id]['ai_history'] = history[-10:]
            
            bot.delete_message(message.chat.id, wait_msg.message_id)
            bot.send_message(message.chat.id, answer, parse_mode="Markdown")
        else:
            bot.delete_message(message.chat.id, wait_msg.message_id)
            error_texts = {
                'uz': "❌ AI xizmatiga ulanishda muammo yuz berdi. Iltimos, keyinroq urinib ko'ring.",
                'ru': "❌ Возникла проблема с подключением к AI сервису. Пожалуйста, попробуйте позже.",
                'en': "❌ There was a problem connecting to the AI service. Please try again later.",
                'zh': "❌ 连接到AI服务时出现问题。请稍后再试。"
            }
            bot.send_message(message.chat.id, error_texts.get(lang, error_texts['uz']))
            user_data[user_id].pop('ai_chat_active', None)
            
    except requests.exceptions.Timeout:
        bot.delete_message(message.chat.id, wait_msg.message_id)
        timeout_texts = {
            'uz': "⏳ AI javob berish uchun juda uzoq kutdi. Iltimos, qisqaroq savol bering yoki keyinroq urinib ko'ring.",
            'ru': "⏳ AI слишком долго отвечает. Пожалуйста, задайте более короткий вопрос или попробуйте позже.",
            'en': "⏳ AI is taking too long to respond. Please ask a shorter question or try again later.",
            'zh': "⏳ AI响应时间过长。请提出更短的问题或稍后再试。"
        }
        bot.send_message(message.chat.id, timeout_texts.get(lang, timeout_texts['uz']))
    except Exception as e:
        bot.delete_message(message.chat.id, wait_msg.message_id)
        logger.error(f"DeepSeek API xatosi: {e}")
        error_texts = {
            'uz': f"❌ Xatolik: {str(e)[:100]}",
            'ru': f"❌ Ошибка: {str(e)[:100]}",
            'en': f"❌ Error: {str(e)[:100]}",
            'zh': f"❌ 错误: {str(e)[:100]}"
        }
        bot.send_message(message.chat.id, error_texts.get(lang, error_texts['uz']))
        user_data[user_id].pop('ai_chat_active', None)

# ==================== MATNLI XABARLARNI QABUL QILISH ====================
@bot.message_handler(content_types=['text'])
def handle_message(message):
    user_id = message.from_user.id
    user_text = message.text
    lang = get_user_lang(user_id)
    
    # 1. Yuklash holati
    if user_id in user_states and user_states[user_id].get('uploading', False):
        handle_upload_state(message, user_id)
        return
    
    if user_id in land_states and land_states[user_id].get('uploading', False):
        handle_land_area_upload_state(message, user_id)
        return
    
    # 2. Maxsus menyu tugmalari
    elif user_text == get_text('menu_lots', user_id):
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        block_buttons = {
            'uz': [
                ("🏭 Angren-1", "block_angren1"),
                ("🏭 Angren-2", "block_angren2"),
                ("🏭 Aqcha", "block_aqcha"),
                ("🏭 Ohangaron", "block_ohangaron")
            ],
            'ru': [
                ("🏭 Angren-1", "block_angren1"),
                ("🏭 Angren-2", "block_angren2"),
                ("🏭 Aqcha", "block_aqcha"),
                ("🏭 Ohangaron", "block_ohangaron")
            ],
            'en': [
                ("🏭 Angren-1", "block_angren1"),
                ("🏭 Angren-2", "block_angren2"),
                ("🏭 Aqcha", "block_aqcha"),
                ("🏭 Ohangaron", "block_ohangaron")
            ],
            'zh': [
                ("🏭 Angren-1区", "block_angren1"),
                ("🏭 Angren-2区", "block_angren2"),
                ("🏭 Aqcha区", "block_aqcha"),
                ("🏭 Ohangaron区", "block_ohangaron")
            ]
        }
        
        for btn_text, callback_data in block_buttons.get(lang, block_buttons['uz']):
            btn = types.InlineKeyboardButton(btn_text, callback_data=callback_data)
            markup.add(btn)
        
        menu_texts = {
            'uz': "*📋 Bo'sh yer maydonlari*\n\nLoyihangiz uchun mos blokni tanlang:",
            'ru': "*📋 Свободные земельные участки*\n\nВыберите подходящий блок для вашего проекта:",
            'en': "*📋 Vacant land areas*\n\nSelect the appropriate block for your project:",
            'zh': "*📋 空地*\n\n为您的项目选择合适的区块:"
        }
        
        bot.send_message(
            message.chat.id,
            menu_texts.get(lang, menu_texts['uz']),
            reply_markup=markup,
            parse_mode="Markdown"
        )
    
    elif user_text == get_text('menu_info', user_id):
        show_info_menu(message, user_id)
    
    elif user_text == get_text('menu_contact', user_id):
        contact_texts = {
            'uz': """☎️ *Aloqa Ma'lumotlari*
*Angren EIZ Direktorati:*
📍 *Manzil:* Angren shahri, A.Temur 7
📞 *Telefon:* +99871 5028202
📧 *Email:* sizangren@gmail.com
🌐 *Veb-sayt:* [www.fez.uz](http://www.fez.uz)""",
            'ru': """☎️ *Контактная Информация*
*Дирекция Angren EIZ:*
📍 *Адрес:* г. Ангрен, А.Темур 7
📞 *Телефон:* +99871 5028202
📧 *Email:* sizangren@gmail.com
🌐 *Веб-сайт:* [www.fez.uz](http://www.fez.uz)""",
            'en': """☎️ *Contact Information*
*Angren EIZ Directorate:*
📍 *Address:* Angren city, A.Temur 7
📞 *Phone:* +99871 5028202
📧 *Email:* sizangren@gmail.com
🌐 *Website:* [www.fez.uz](http://www.fez.uz)""",
            'zh': """☎️ *联系信息*
*安格伦经济特区管理局:*
📍 *地址:* 安格伦市, A.Temur 7
📞 *电话:* +99871 5028202
📧 *邮箱:* sizangren@gmail.com
🌐 *网站:* [www.fez.uz](http://www.fez.uz)"""
        }
        bot.send_message(message.chat.id, contact_texts.get(lang, contact_texts['uz']), parse_mode="Markdown")
    
    elif user_text == get_text('menu_documents', user_id):
        show_documents_menu(message, user_id)
    
    elif user_text == get_text('menu_language', user_id):
        show_language_menu(message)
    
    elif user_text == get_text('doc_list', user_id):
        show_documents_list(message, user_id)
    
    # Admin funksiyalari
    elif user_text == get_text('doc_upload', user_id):
        if is_admin(user_id):
            start_document_upload(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('not_admin', user_id))
    elif user_text == get_text('delete_doc', user_id):
        if is_admin(user_id):
            show_delete_documents_menu(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('not_admin', user_id))
    
    # Bo'sh yer maydonlari admin funksiyalari
    elif user_text == get_text('add_land_area', user_id):
        if is_admin(user_id):
            start_land_area_upload(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('not_admin', user_id))
    elif user_text == get_text('land_list', user_id):
        show_land_areas_list(message, user_id)
    
    elif user_text == get_text('land_delete', user_id):
        if is_admin(user_id):
            show_delete_land_areas_menu(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('not_admin', user_id))
    
    elif user_text == get_text('manage_land_areas', user_id):
        if is_admin(user_id):
            show_admin_menu(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('not_admin', user_id))
    
    elif user_text == get_text('cancel_upload', user_id):
        if user_id in user_states:
            user_states.pop(user_id)
        if user_id in land_states:
            if land_states[user_id]['step'] == 'upload_photo' and land_states[user_id]['area_data'].get('photo_path'):
                try:
                    os.remove(land_states[user_id]['area_data']['photo_path'])
                except:
                    pass
            land_states.pop(user_id)
        
        bot.send_message(message.chat.id, get_text('upload_cancelled', user_id))
        show_main_menu(message, user_id)
    
    elif user_text == get_text('skip_photo', user_id):
        if user_id in land_states and land_states[user_id]['step'] == 'upload_photo':
            area_data = land_states[user_id]['area_data']
            area_data['photo_path'] = None
            area_id = add_land_area(area_data)
            bot.send_message(
                message.chat.id,
                get_text('land_success', user_id) + f"\nID: {area_id}"
            )
            land_states.pop(user_id)
            show_main_menu(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('select_menu', user_id))
    
    elif user_text == get_text('back_main', user_id):
        show_main_menu(message, user_id)
    
    # AI Maslahatchi
    elif user_text == get_text('menu_ai', user_id):
        if not deepseek_available:
            bot.send_message(message.chat.id, get_text('ai_error', user_id))
        else:
            start_ai_chat(message, user_id)
    
    elif user_text == get_text('clear_chat', user_id):
        clear_ai_chat(message, user_id)
    
    # 3. Oddiy matnli xabar (AI ga yuborish)
    elif deepseek_available:
        if user_id in user_data and user_data[user_id].get('ai_chat_active'):
            send_to_deepseek(message, user_id)
        elif user_text and len(user_text) > 5:
            send_to_deepseek(message, user_id)
        else:
            bot.send_message(message.chat.id, get_text('select_menu', user_id))
    
    else:
        bot.send_message(message.chat.id, get_text('select_menu', user_id))

# Botni ishga tushirish
if __name__ == "__main__":
    init_db()
    logger.info("Bot ishga tushdi...")
    bot.infinity_polling()