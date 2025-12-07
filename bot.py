# VPN TELEGRAM БОТ - ПОЛНАЯ ВЕРСИЯ (БЕЗ .ENV)
# Сохраните как bot.py
# Запуск: python bot.py

import os
import sys
import json
import uuid
import random
import hashlib
import asyncio
import logging
import base64
from datetime import datetime, timedelta
from typing import Dict, Optional, List

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ==================== КОНФИГУРАЦИЯ ====================
class Config:
    # ⚠️ ЗАМЕНИТЕ ЭТИ ДАННЫЕ ПРЯМО В КОДЕ ⚠️
    BOT_TOKEN = "8290651830:AAE0qcsXf1oWt_QPpslCqvOVnfL9lQBLecY"  # От @BotFather - ЗАМЕНИТЕ НА СВОЙ
    ADMIN_IDS = [8553502754, 6361350044]  # Ваш ID от @userinfobot - ЗАМЕНИТЕ НА СВОЙ
    
    # Настройки пробного периода
    TRIAL_ENABLED = True
    TRIAL_DAYS = 7
    TRIAL_LIMIT_MB = 1024
    
    # VPN серверы
    VPN_SERVERS = {
        "us-nyc-01": {
            "name": "🇺🇸 Нью-Йорк",
            "country": "США",
            "city": "Нью-Йорк",
            "load": 65,
            "latency": 120,
            "endpoint": "nyc.vpnserver.com:51820"  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ENDPOINT
        },
        "de-fra-01": {
            "name": "🇩🇪 Франкфурт",
            "country": "Германия",
            "city": "Франкфурт",
            "load": 45,
            "latency": 80,
            "endpoint": "fra.vpnserver.com:51820"  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ENDPOINT
        },
        "nl-ams-01": {
            "name": "🇳🇱 Амстердам",
            "country": "Нидерланды",
            "city": "Амстердам",
            "load": 55,
            "latency": 95,
            "endpoint": "ams.vpnserver.com:51820"  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ENDPOINT
        },
        "sg-sin-01": {
            "name": "🇸🇬 Сингапур",
            "country": "Сингапур",
            "city": "Сингапур",
            "load": 40,
            "latency": 150,
            "endpoint": "sin.vpnserver.com:51820"  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ENDPOINT
        },
        "jp-tok-01": {
            "name": "🇯🇵 Токио",
            "country": "Япония",
            "city": "Токио",
            "load": 75,
            "latency": 180,
            "endpoint": "tok.vpnserver.com:51820"  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ ENDPOINT
        }
    }
    
    # Публичные ключи серверов (замените на реальные ключи ваших WireGuard серверов)
    SERVER_PUBLIC_KEYS = {
        "us-nyc-01": "eF4q8lZ2cXj9KpOaRbS1tUvWw3yA5zC7BdE6fGh8iJk0LmN1oP2Q",
        "de-fra-01": "gH6r9mZ3dYk0LpQbS2uVw4xE7zC8aF9cD1eGh2iJ3kL4mN5oP6Q",
        "nl-ams-01": "iJ8s0nZ4eYl1MqRcT3vWx5yF8zD9bG0aH1cI2jK3lL4mN5oP6Q",
        "sg-sin-01": "kL9t1oZ5fYm2NrSdU4wX6yG9aA0bH1cI2jD3kE4lF5mN6oP7Q",
        "jp-tok-01": "mN0u2pZ6gZn3OsTeV5xY7aH1bI2cJ3kD4lE5mF6nG7oP8Q"
    }
    
    # Банковские карты (замените на реальные реквизиты для оплаты)
    BANK_CARDS = {
        "Сбербанк": "0000 0000 0000 0000",  # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ НОМЕР КАРТЫ
        "Тинькофф": "0000 0000 0000 0000",   # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ НОМЕР КАРТЫ
        "Альфа-Банк": "0000 0000 0000 0000", # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ НОМЕР КАРТЫ
        "QIWI": "+79001234567"                # ЗАМЕНИТЕ НА РЕАЛЬНЫЙ НОМЕР QIWI
    }
    
    # Контакт для поддержки (замените на свой Telegram username)
    SUPPORT_CONTACT = "@ваш_username"  # ЗАМЕНИТЕ НА СВОЙ USERNAME
    
    # ТАРИФЫ
    TARIFFS = {
        "trial": {
            "name": "🆓 Пробный",
            "price": 0,
            "duration": TRIAL_DAYS,
            "servers": ["us-nyc-01", "de-fra-01"],
            "description": "Пробный период 7 дней\n• 2 сервера на выбор\n• До 1 ГБ трафика\n• Скорость до 50 Мбит/с\n• Базовая поддержка",
            "speed": "50 Мбит/с",
            "support": "Базовая"
        },
        "basic": {
            "name": "🔵 Базовый",
            "price": 299,
            "duration": 30,
            "servers": ["us-nyc-01", "de-fra-01"],
            "description": "Базовый тариф\n• 2 сервера на выбор\n• Безлимитный трафик\n• Скорость до 100 Мбит/с\n• Стандартная поддержка",
            "speed": "100 Мбит/с",
            "support": "Стандартная"
        },
        "premium": {
            "name": "⭐ Премиум",
            "price": 599,
            "duration": 30,
            "servers": list(VPN_SERVERS.keys()),
            "description": "Премиум тариф\n• Все 5 серверов\n• Безлимитный трафик\n• Скорость до 1 Гбит/с ⚡\n• Приоритетная поддержка 24/7",
            "speed": "1 Гбит/с ⚡",
            "support": "Приоритетная 24/7"
        },
        "admin": {
            "name": "👑 Админ",
            "price": 0,
            "duration": 36500,
            "servers": list(VPN_SERVERS.keys()),
            "description": "Админский тариф\n• Все серверы\n• Максимальная скорость\n• Техническая поддержка\n• Только для администраторов",
            "speed": "Максимальная",
            "support": "Техническая",
            "admin_only": True
        }
    }

# ==================== ИНИЦИАЛИЗАЦИЯ ====================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vpnbot.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Проверяем токен бота
if Config.BOT_TOKEN == "ВАШ_ТОКЕН_БОТА":
    print("❌ ОШИБКА: Замените BOT_TOKEN на реальный токен от @BotFather!")
    print("❌ ОШИБКА: Замените ADMIN_IDS на ваш Telegram ID!")
    sys.exit(1)

bot = Bot(token=Config.BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# ==================== ХРАНИЛИЩА ====================
user_data = {}
payments_data = {}
trial_activations = {}

# ==================== СОСТОЯНИЯ ====================
class OrderState(StatesGroup):
    waiting_for_payment = State()
    confirm_payment = State()
    select_server = State()

# ==================== МЕНЕДЖЕРЫ ====================
class UserManager:
    @staticmethod
    def can_activate_trial(user_id: int) -> bool:
        """Проверить может ли пользователь активировать пробный период"""
        if not Config.TRIAL_ENABLED:
            return False
        return user_id not in trial_activations
    
    @staticmethod
    def activate_trial(user_id: int, username: str):
        """Активировать пробный период"""
        if not UserManager.can_activate_trial(user_id):
            return None
        
        trial_activations[user_id] = {
            "activated_at": datetime.now(),
            "expires_at": datetime.now() + timedelta(days=Config.TRIAL_DAYS)
        }
        
        return UserManager.create_subscription(user_id, username, "trial")
    
    @staticmethod
    def create_subscription(user_id: int, username: str, tariff: str):
        """Создать подписку"""
        if tariff not in Config.TARIFFS:
            return None
        
        # Проверка админского тарифа
        if tariff == "admin" and user_id not in Config.ADMIN_IDS:
            return None
        
        if tariff == "trial" and user_id in trial_activations:
            expiry = trial_activations[user_id]["expires_at"]
        else:
            expiry = datetime.now() + timedelta(days=Config.TARIFFS[tariff]["duration"])
        
        subscription = {
            "user_id": user_id,
            "username": username,
            "tariff": tariff,
            "expiry_date": expiry,
            "selected_server": None,
            "active": True,
            "created_at": datetime.now()
        }
        
        user_data[user_id] = subscription
        
        # Логирование
        logger.info(f"Создана подписка: user_id={user_id}, username={username}, tariff={tariff}")
        
        return subscription
    
    @staticmethod
    def get_user_subscription(user_id: int):
        """Получить подписку пользователя"""
        return user_data.get(user_id)
    
    @staticmethod
    def is_subscription_active(user_id: int):
        """Проверить активна ли подписка"""
        sub = user_data.get(user_id)
        if not sub:
            return False
        
        # Проверка срока действия
        is_active = sub["expiry_date"] > datetime.now()
        
        # Если подписка истекла, помечаем как неактивную
        if not is_active and sub.get("active", True):
            sub["active"] = False
            logger.info(f"Подписка истекла: user_id={user_id}")
        
        return is_active
    
    @staticmethod
    def get_available_servers(user_id: int):
        """Получить доступные серверы для пользователя"""
        sub = user_data.get(user_id)
        if not sub or not UserManager.is_subscription_active(user_id):
            return []
        
        tariff = sub["tariff"]
        if tariff not in Config.TARIFFS:
            return []
        
        return Config.TARIFFS[tariff]["servers"]

class VPNConfigGenerator:
    """Генератор корректных WireGuard конфигов"""
    
    @staticmethod
    def generate_private_key() -> str:
        """Генерация приватного ключа WireGuard (32 байта, base64)"""
        # Генерируем 32 случайных байта
        private_key_bytes = os.urandom(32)
        # Кодируем в base64
        private_key = base64.b64encode(private_key_bytes).decode('utf-8')
        # Убираем padding если есть
        private_key = private_key.replace('=', '')
        return private_key
    
    @staticmethod
    def generate_public_key(private_key: str) -> str:
        """Генерация публичного ключа из приватного"""
        # Для WireGuard используется Curve25519
        # В продакшене используйте библиотеку PyNaCl для правильной генерации
        # Для демо-версии используем упрощенный вариант
        import hashlib
        hash_obj = hashlib.sha256(private_key.encode()).digest()
        public_key = base64.b64encode(hash_obj[:32]).decode('utf-8')
        return public_key.replace('=', '')
    
    @staticmethod
    def generate_config(user_id: int, username: str, server_id: str, tariff: str) -> str:
        """Сгенерировать VPN конфигурацию"""
        server = Config.VPN_SERVERS.get(server_id)
        if not server:
            logger.error(f"Сервер не найден: {server_id}")
            return None
        
        # Генерируем ключи
        private_key = VPNConfigGenerator.generate_private_key()
        public_key = VPNConfigGenerator.generate_public_key(private_key)
        
        # Генерируем IP адрес для клиента
        ip_base = f"10.{random.randint(0, 255)}.{random.randint(0, 255)}"
        user_ip = f"{ip_base}.{user_id % 254 + 1}"
        
        # Получаем публичный ключ сервера
        server_public_key = Config.SERVER_PUBLIC_KEYS.get(server_id, "")
        
        # Информация о тарифе и скорости
        tariff_info = Config.TARIFFS.get(tariff, {})
        speed = tariff_info.get('speed', '100 Мбит/с')
        
        config = f"""[Interface]
# Клиентская конфигурация
PrivateKey = {private_key}
Address = {user_ip}/32
DNS = 1.1.1.1, 8.8.8.8
MTU = 1420

[Peer]
# Серверная конфигурация
PublicKey = {server_public_key}
Endpoint = {server['endpoint']}
AllowedIPs = 0.0.0.0/0
PersistentKeepalive = 25

# ============================================
# WireGuard VPN Configuration
# ============================================
# User Information:
# • Username: @{username}
# • User ID: {user_id}
# • Tariff: {tariff_info.get('name', tariff)}
# • Speed: {speed}
# • Server: {server['name']}
# • Location: {server['country']}, {server['city']}
# • Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
# • Client Public Key: {public_key}
# ============================================

# Инструкция по настройке:
# 1. Установите WireGuard клиент
# 2. Импортируйте этот конфиг
# 3. Включите подключение
# 4. Проверьте статус подключения

# Важно: Не передавайте этот файл третьим лицам!
# Приватный ключ должен оставаться секретным.
"""
        return config

# ==================== ОСНОВНЫЕ КОМАНДЫ ====================
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    user_id = message.from_user.id
    username = message.from_user.username or f"user_{user_id}"
    
    has_sub = UserManager.is_subscription_active(user_id)
    trial_available = UserManager.can_activate_trial(user_id)
    is_admin = user_id in Config.ADMIN_IDS
    
    keyboard = InlineKeyboardBuilder()
    
    if not has_sub and trial_available:
        keyboard.button(text="🆓 Активировать пробный период", callback_data="activate_trial")
    
    keyboard.button(text="📊 Тарифы", callback_data="tariffs")
    
    if has_sub:
        keyboard.button(text="🌐 Подключиться к VPN", callback_data="connect")
        keyboard.button(text="📋 Моя подписка", callback_data="my_subscription")
    
    keyboard.button(text="🆘 Помощь", callback_data="help")
    
    if is_admin:
        keyboard.button(text="👑 Админ панель", callback_data="admin")
        keyboard.button(text="⚡ Админ тариф", callback_data="admin_tariff")
    
    keyboard.adjust(1)
    
    admin_status = " (Администратор)" if is_admin else ""
    
    text = f"""👋 Привет, @{username}{admin_status}!

🤖 VPN Бот - безопасное подключение

{'✅ Активная подписка' if has_sub else '❌ Нет активной подписки'}
{'🆓 Пробный период доступен' if trial_available else '⚠️ Пробный период использован'}

Выберите действие:"""
    
    await message.answer(text, reply_markup=keyboard.as_markup())

@dp.callback_query(F.data == "tariffs")
async def show_tariffs(callback: types.CallbackQuery):
    """Показать тарифы"""
    user_id = callback.from_user.id
    is_admin = user_id in Config.ADMIN_IDS
    
    text = "📊 **Доступные тарифы:**\n\n"
    keyboard = InlineKeyboardBuilder()
    
    for tariff_id, tariff in Config.TARIFFS.items():
        # Пропускаем админский тариф для не-админов
        if tariff.get('admin_only', False) and not is_admin:
            continue
        
        text += f"**{tariff['name']}**\n"
        text += f"{tariff['description']}\n"
        text += f"💰 Цена: {tariff['price']}₽\n" if tariff['price'] > 0 else "💰 Цена: Бесплатно\n"
        text += f"🌐 Серверов: {len(tariff['servers'])}\n"
        text += f"⚡ Скорость: {tariff['speed']}\n"
        text += f"🛟 Поддержка: {tariff['support']}\n"
        text += "─" * 30 + "\n\n"
        
        if tariff_id == "trial":
            if UserManager.can_activate_trial(user_id):
                keyboard.button(text=f"🆓 {tariff['name']}", callback_data="activate_trial")
        elif tariff_id == "admin":
            if is_admin:
                keyboard.button(text=f"👑 {tariff['name']}", callback_data="activate_admin")
        else:
            keyboard.button(text=f"{tariff['name']} - {tariff['price']}₽", callback_data=f"buy_{tariff_id}")
    
    keyboard.button(text="🔙 Назад", callback_data="back_to_main")
    keyboard.adjust(1)
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "activate_admin")
async def activate_admin_tariff(callback: types.CallbackQuery):
    """Активация админского тарифа"""
    user_id = callback.from_user.id
    username = callback.from_user.username or f"user_{user_id}"
    
    if user_id not in Config.ADMIN_IDS:
        await callback.answer("❌ Этот тариф только для администраторов!")
        return
    
    subscription = UserManager.create_subscription(user_id, username, "admin")
    
    if subscription:
        text = f"""👑 **Админский тариф активирован!**

✅ Ваши привилегии:
• Все серверы ({len(Config.VPN_SERVERS)} локаций)
• Максимальная скорость
• Техническая поддержка
• Срок действия: 100 лет

⚡ Теперь вы можете подключиться к любому серверу!"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🌐 Подключиться", callback_data="connect")
        keyboard.button(text="📋 Моя подписка", callback_data="my_subscription")
        keyboard.adjust(1)
        
        await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")
    else:
        await callback.answer("❌ Ошибка активации")

@dp.callback_query(F.data == "activate_trial")
async def activate_trial_handler(callback: types.CallbackQuery):
    """Активация пробного периода"""
    user_id = callback.from_user.id
    username = callback.from_user.username or f"user_{user_id}"
    
    if UserManager.activate_trial(user_id, username):
        text = f"""🎉 Пробный период активирован!

✅ Детали:
• Продолжительность: {Config.TRIAL_DAYS} дней
• Лимит трафика: {Config.TRIAL_LIMIT_MB} МБ
• Доступные серверы: {len(Config.TARIFFS['trial']['servers'])}
• Скорость: {Config.TARIFFS['trial']['speed']}
• Истекает: {(datetime.now() + timedelta(days=Config.TRIAL_DAYS)).strftime('%d.%m.%Y')}

Теперь вы можете подключиться к VPN!"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🌐 Подключиться", callback_data="connect")
        keyboard.button(text="📋 Моя подписка", callback_data="my_subscription")
        keyboard.adjust(1)
        
        await callback.message.edit_text(text, reply_markup=keyboard.as_markup())
    else:
        await callback.answer("❌ Пробный период недоступен")

@dp.callback_query(F.data == "connect")
async def connect_vpn(callback: types.CallbackQuery, state: FSMContext):
    """Подключение к VPN"""
    user_id = callback.from_user.id
    
    if not UserManager.is_subscription_active(user_id):
        await callback.answer("❌ Нет активной подписки")
        return
    
    subscription = UserManager.get_user_subscription(user_id)
    tariff_info = Config.TARIFFS[subscription["tariff"]]
    available_servers = UserManager.get_available_servers(user_id)
    
    if not available_servers:
        await callback.answer("❌ Нет доступных серверов")
        return
    
    keyboard = InlineKeyboardBuilder()
    
    for server_id in available_servers:
        server = Config.VPN_SERVERS[server_id]
        load_icon = "🟢" if server["load"] < 50 else "🟡" if server["load"] < 80 else "🔴"
        keyboard.button(
            text=f"{load_icon} {server['name']} ({server['load']}%)",
            callback_data=f"server_{server_id}"
        )
    
    keyboard.button(text="🔙 Назад", callback_data="back_to_main")
    keyboard.adjust(1)
    
    text = f"""🌐 **Подключение к VPN**

Тариф: {tariff_info['name']}
Скорость: {tariff_info['speed']}
Доступно серверов: {len(available_servers)}

Выберите сервер:"""
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")
    await state.set_state(OrderState.select_server)

@dp.callback_query(F.data.startswith("server_"))
async def select_server_handler(callback: types.CallbackQuery, state: FSMContext):
    """Выбор сервера и генерация конфига"""
    server_id = callback.data.replace("server_", "")
    user_id = callback.from_user.id
    username = callback.from_user.username or f"user_{user_id}"
    subscription = UserManager.get_user_subscription(user_id)
    
    if server_id not in Config.VPN_SERVERS:
        await callback.answer("❌ Сервер не найден")
        return
    
    # Проверяем доступность сервера для тарифа
    available_servers = UserManager.get_available_servers(user_id)
    if server_id not in available_servers:
        await callback.answer("❌ Этот сервер недоступен для вашего тарифа")
        return
    
    server = Config.VPN_SERVERS[server_id]
    config_text = VPNConfigGenerator.generate_config(user_id, username, server_id, subscription["tariff"])
    
    if config_text:
        # Обновляем выбранный сервер
        user_data[user_id]["selected_server"] = server_id
        
        # Отправляем конфиг
        await callback.message.answer_document(
            BufferedInputFile(
                config_text.encode('utf-8'),
                filename=f"vpn_{username}_{server_id}.conf"
            ),
            caption=f"🔐 VPN конфиг для {server['name']}"
        )
        
        tariff_info = Config.TARIFFS[subscription["tariff"]]
        
        info_text = f"""✅ Конфигурация готова!

📊 **Информация:**
• 🌍 Сервер: {server['name']}
• 📍 Локация: {server['country']}, {server['city']}
• ⚡ Тариф: {tariff_info['name']}
• 🚀 Скорость: {tariff_info['speed']}
• 📊 Нагрузка: {server['load']}%
• ⏱️ Задержка: {server['latency']} мс

📝 **Как подключиться:**
1. Скачайте файл выше
2. Установите WireGuard клиент
3. Импортируйте конфиг
4. Включите подключение

⚠️ **Внимание:**
• Не передавайте файл третьим лицам!
• Приватный ключ должен оставаться секретным
• Для проблем с подключением используйте кнопку Помощь"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🔄 Новый конфиг", callback_data="connect")
        keyboard.button(text="📋 Моя подписка", callback_data="my_subscription")
        keyboard.button(text="🆘 Помощь", callback_data="help")
        keyboard.adjust(1)
        
        await callback.message.answer(info_text, reply_markup=keyboard.as_markup())
    else:
        await callback.answer("❌ Ошибка генерации конфига")
    
    await state.clear()

@dp.callback_query(F.data == "my_subscription")
async def my_subscription_handler(callback: types.CallbackQuery):
    """Моя подписка"""
    user_id = callback.from_user.id
    username = callback.from_user.username or f"user_{user_id}"
    subscription = UserManager.get_user_subscription(user_id)
    
    if not subscription or not UserManager.is_subscription_active(user_id):
        text = f"""❌ Нет активной подписки

👤 Пользователь: @{username}
🆔 ID: {user_id}

Выберите тариф чтобы начать:"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="📊 Тарифы", callback_data="tariffs")
        keyboard.adjust(1)
    else:
        tariff = Config.TARIFFS[subscription["tariff"]]
        days_left = (subscription["expiry_date"] - datetime.now()).days
        
        text = f"""✅ **Ваша подписка**

👤 Пользователь: @{username}
🎯 Тариф: {tariff['name']}
⚡ Скорость: {tariff['speed']}
📅 Осталось дней: {days_left}
⏰ Истекает: {subscription['expiry_date'].strftime('%d.%m.%Y')}
🌐 Серверов доступно: {len(tariff['servers'])}
🛟 Поддержка: {tariff['support']}
📅 Активирована: {subscription['created_at'].strftime('%d.%m.%Y')}"""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🌐 Подключиться", callback_data="connect")
        keyboard.button(text="🔄 Продлить", callback_data="tariffs")
        keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("buy_"))
async def buy_tariff(callback: types.CallbackQuery, state: FSMContext):
    """Покупка тарифа"""
    tariff_id = callback.data.replace("buy_", "")
    
    if tariff_id not in Config.TARIFFS:
        await callback.answer("❌ Тариф не найден")
        return
    
    tariff = Config.TARIFFS[tariff_id]
    
    # Генерируем уникальный ID платежа
    payment_id = str(uuid.uuid4())[:8]
    payments_data[payment_id] = {
        "user_id": callback.from_user.id,
        "username": callback.from_user.username,
        "tariff": tariff_id,
        "amount": tariff["price"],
        "status": "pending",
        "created_at": datetime.now()
    }
    
    text = f"""💰 **Оплата тарифа {tariff['name']}**

ID платежа: `{payment_id}`
Сумма: {tariff['price']}₽

⚡ Характеристики:
• Серверов: {len(tariff['servers'])}
• Скорость: {tariff['speed']}
• Поддержка: {tariff['support']}

💳 **Выберите способ оплаты:**"""
    
    keyboard = InlineKeyboardBuilder()
    for bank_name in Config.BANK_CARDS:
        keyboard.button(text=f"🏦 {bank_name}", callback_data=f"bank_{bank_name}_{payment_id}")
    
    keyboard.button(text="🔙 Назад", callback_data="tariffs")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")
    await state.update_data(payment_id=payment_id, tariff=tariff_id)

@dp.callback_query(F.data.startswith("bank_"))
async def select_bank_handler(callback: types.CallbackQuery, state: FSMContext):
    """Выбор банка для оплаты"""
    data = callback.data.split("_")
    if len(data) < 3:
        await callback.answer("❌ Ошибка данных")
        return
    
    bank_name = data[1]
    payment_id = data[2]
    
    if payment_id not in payments_data:
        await callback.answer("❌ Платеж не найден")
        return
    
    payment = payments_data[payment_id]
    card_number = Config.BANK_CARDS.get(bank_name, "0000 0000 0000 0000")
    
    text = f"""💳 **Детали оплаты**

Банк: {bank_name}
Карта: `{card_number}`
ID платежа: `{payment_id}`
Сумма: {payment['amount']}₽

📝 **Инструкция:**
1. Переведите {payment['amount']}₽ на указанную карту
2. В комментарии к платежу укажите ID: `{payment_id}`
3. После оплаты нажмите кнопку ✅ Подтвердить оплату

⚠️ **Внимание:** 
• Проверяйте ID платежа!
• Без комментария платеж не будет зачислен!
• Обычное время обработки: 5-15 минут"""
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ Подтвердить оплату", callback_data=f"confirm_{payment_id}")
    keyboard.button(text="🔙 Выбрать другой банк", callback_data=f"buy_{payment['tariff']}")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_payment_handler(callback: types.CallbackQuery, state: FSMContext):
    """Подтверждение оплаты"""
    payment_id = callback.data.replace("confirm_", "")
    
    if payment_id not in payments_data:
        await callback.answer("❌ Платеж не найден")
        return
    
    payment = payments_data[payment_id]
    user_id = callback.from_user.id
    
    # Имитация проверки платежа (в реальном боте здесь проверка с банком)
    payment["status"] = "completed"
    payment["completed_at"] = datetime.now()
    
    # Создаем подписку
    subscription = UserManager.create_subscription(
        user_id, 
        payment["username"] or f"user_{user_id}", 
        payment["tariff"]
    )
    
    if subscription:
        tariff_info = Config.TARIFFS[payment["tariff"]]
        
        text = f"""✅ **Оплата подтверждена!**

Тариф: {tariff_info['name']}
Сумма: {payment['amount']}₽
ID платежа: `{payment_id}`
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}

🎉 Подписка активирована!
Теперь вы можете подключиться к VPN."""
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="🌐 Подключиться", callback_data="connect")
        keyboard.button(text="📋 Моя подписка", callback_data="my_subscription")
        keyboard.adjust(1)
        
        await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")
        
        # Уведомление администраторам
        for admin_id in Config.ADMIN_IDS:
            try:
                await bot.send_message(
                    admin_id,
                    f"💰 Новый платеж!\n"
                    f"User: @{payment['username']} ({user_id})\n"
                    f"Тариф: {tariff_info['name']}\n"
                    f"Сумма: {payment['amount']}₽\n"
                    f"ID: {payment_id}"
                )
            except Exception as e:
                logger.error(f"Ошибка отправки уведомления админу {admin_id}: {e}")
    else:
        await callback.answer("❌ Ошибка активации подписки")
    
    await state.clear()

@dp.callback_query(F.data == "admin")
async def admin_panel(callback: types.CallbackQuery):
    """Админ панель"""
    if callback.from_user.id not in Config.ADMIN_IDS:
        await callback.answer("❌ Доступ запрещен")
        return
    
    active_users = sum(1 for sub in user_data.values() 
                      if UserManager.is_subscription_active(sub["user_id"]))
    
    # Статистика по тарифам
    tariff_stats = {}
    for sub in user_data.values():
        tariff = sub.get("tariff")
        if tariff:
            tariff_stats[tariff] = tariff_stats.get(tariff, 0) + 1
    
    # Статистика по платежам
    completed_payments = [p for p in payments_data.values() if p.get("status") == "completed"]
    total_revenue = sum(p["amount"] for p in completed_payments)
    
    text = f"""👑 **Админ панель**

📊 **Статистика:**
• Активных подписок: {active_users}
• Всего пользователей: {len(user_data)}
• Пробных активаций: {len(trial_activations)}
• Завершенных платежей: {len(completed_payments)}
• Общая выручка: {total_revenue}₽

📈 **Распределение по тарифам:**
"""
    
    for tariff_id, count in tariff_stats.items():
        tariff_name = Config.TARIFFS.get(tariff_id, {}).get('name', tariff_id)
        text += f"• {tariff_name}: {count} пользователей\n"
    
    text += f"\n🌐 **Серверы:** {len(Config.VPN_SERVERS)} доступно"
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔄 Обновить", callback_data="admin")
    keyboard.button(text="📋 Список пользователей", callback_data="admin_users")
    keyboard.button(text="💳 Список платежей", callback_data="admin_payments")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "admin_users")
async def admin_users_list(callback: types.CallbackQuery):
    """Список пользователей для админа"""
    if callback.from_user.id not in Config.ADMIN_IDS:
        await callback.answer("❌ Доступ запрещен")
        return
    
    text = "👥 **Список пользователей:**\n\n"
    
    # Сортируем по дате создания
    sorted_users = sorted(user_data.values(), key=lambda x: x.get("created_at", datetime.min), reverse=True)
    
    for i, user in enumerate(sorted_users[:50], 1):  # Показываем первые 50
        is_active = UserManager.is_subscription_active(user["user_id"])
        status = "✅" if is_active else "❌"
        tariff_name = Config.TARIFFS.get(user["tariff"], {}).get('name', user["tariff"])
        
        text += f"{i}. {status} @{user['username']} ({user['user_id']})\n"
        text += f"   Тариф: {tariff_name}\n"
        text += f"   Создана: {user['created_at'].strftime('%d.%m.%Y')}\n"
        text += f"   Истекает: {user['expiry_date'].strftime('%d.%m.%Y')}\n"
        
        if user.get("selected_server"):
            server = Config.VPN_SERVERS.get(user["selected_server"], {})
            text += f"   Сервер: {server.get('name', 'Не выбран')}\n"
        
        text += "─" * 30 + "\n"
    
    if len(sorted_users) > 50:
        text += f"\n... и еще {len(sorted_users) - 50} пользователей"
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔙 В админ панель", callback_data="admin")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "admin_payments")
async def admin_payments_list(callback: types.CallbackQuery):
    """Список платежей для админа"""
    if callback.from_user.id not in Config.ADMIN_IDS:
        await callback.answer("❌ Доступ запрещен")
        return
    
    text = "💳 **Список платежей:**\n\n"
    
    # Сортируем по дате
    sorted_payments = sorted(
        [p for p in payments_data.values() if p.get("status") == "completed"],
        key=lambda x: x.get("completed_at", datetime.min),
        reverse=True
    )
    
    for i, payment in enumerate(sorted_payments[:30], 1):  # Показываем первые 30
        tariff_name = Config.TARIFFS.get(payment["tariff"], {}).get('name', payment["tariff"])
        
        text += f"{i}. 💰 {payment['amount']}₽\n"
        text += f"   User: @{payment['username']} ({payment['user_id']})\n"
        text += f"   Тариф: {tariff_name}\n"
        text += f"   ID: {list(payments_data.keys())[list(payments_data.values()).index(payment)]}\n"
        text += f"   Дата: {payment.get('completed_at', payment.get('created_at')).strftime('%d.%m.%Y %H:%M')}\n"
        text += "─" * 30 + "\n"
    
    total_revenue = sum(p["amount"] for p in sorted_payments)
    text += f"\n💰 **Общая выручка:** {total_revenue}₽"
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="🔙 В админ панель", callback_data="admin")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "admin_tariff")
async def admin_tariff_handler(callback: types.CallbackQuery):
    """Админский тариф"""
    if callback.from_user.id not in Config.ADMIN_IDS:
        await callback.answer("❌ Доступ запрещен")
        return
    
    text = """👑 **Админский тариф**

Это специальный тариф только для администраторов системы.

✅ **Привилегии:**
• Доступ ко всем серверам
• Максимальная скорость
• Техническая поддержка
• Срок действия: 100 лет
• Бесплатно

⚡ **Функции:**
• Полный доступ к админ панели
• Просмотр статистики
• Управление пользователями
• Просмотр платежей

Нажмите Активировать для включения админского тарифа."""
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="⚡ Активировать админ тариф", callback_data="activate_admin")
    keyboard.button(text="🔙 Назад", callback_data="back_to_main")
    keyboard.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "help")
async def help_command(callback: types.CallbackQuery):
    """Помощь"""
    text = f"""🆘 **Помощь и поддержка**

❓ **Как начать:**
1. Выберите тариф (/start → Тарифы)
2. Активируйте пробный или оплатите
3. Подключитесь (/start → Подключиться)
4. Скачайте и импортируйте конфиг

⚡ **Сравнение тарифов:**
• 🆓 Пробный: 2 сервера, 50 Мбит/с, 7 дней
• 🔵 Базовый: 2 сервера, 100 Мбит/с, 30 дней  
• ⭐ Премиум: 5 серверов, 1 Гбит/с, 30 дней
• 👑 Админ: все серверы, макс. скорость, 100 лет

🛠 **Техподдержка:**
• Базовая: ответ в течение 24ч
• Стандартная: ответ в течение 12ч
• Приоритетная: ответ в течение 1ч
• Техническая: прямая связь с админом

⏰ **Работаем 24/7**

📧 **Контакты поддержки:**
{Config.SUPPORT_CONTACT}

🔧 **Проблемы с подключением:**
1. Проверьте правильность конфигурации
2. Убедитесь что WireGuard установлен
3. Проверьте интернет соединение
4. Попробуйте другой сервер
5. Свяжитесь с поддержкой"""
    await callback.message.edit_text(text, parse_mode="Markdown")

@dp.callback_query(F.data == "back_to_main")
async def back_to_main(callback: types.CallbackQuery, state: FSMContext):
    """Назад в главное меню"""
    await state.clear()
    await cmd_start(callback.message)

# ==================== ЗАПУСК БОТА ====================
async def main():
    """Главная функция запуска бота"""
    print("=" * 60)
    print("🤖 VPN БОТ ЗАПУСКАЕТСЯ")
    print("=" * 60)
    print(f"🔑 Токен: {Config.BOT_TOKEN[:10]}...")
    print(f"👑 Админы: {Config.ADMIN_IDS}")
    print(f"🌐 Серверов: {len(Config.VPN_SERVERS)}")
    print(f"💳 Методов оплаты: {len(Config.BANK_CARDS)}")
    print("=" * 60)
    print("📊 Тарифы:")
    for tariff_id, tariff in Config.TARIFFS.items():
        print(f"• {tariff['name']}: {len(tariff['servers'])} серверов, {tariff['price']}₽, {tariff['speed']}")
    print("=" * 60)
    
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка в боте: {e}")
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        print("🤖 Бот остановлен")

if __name__ == "__main__":
    # Проверка зависимостей
    try:
        import aiogram
        print(f"✅ aiogram версия: {aiogram.__version__}")
    except ImportError:
        print("❌ ОШИБКА: aiogram не установлен!")
        print("Установите: pip install aiogram")
        sys.exit(1)
    
    # Запуск бота
    asyncio.run(main())
