from aiogram import Dispatcher

# ИМПОРТ: функция для загрузки системы локализации
from fluent_loader import get_fluent_localization
# ИМПОРТ: middleware для интернационализации
from middlewares import L10nMiddleware

# 1. ИНИЦИАЛИЗАЦИЯ СИСТЕМЫ ЛОКАЛИЗАЦИИ
# ВЫЗОВ: get_fluent_localization() из fluent_loader.py
# Назначение: загрузка переводов и ресурсов для разных языков
locale = get_fluent_localization()

# 2. СОЗДАНИЕ ДИСПЕТЧЕРА
# Назначение: главный роутер сообщений и событий бота
dp = Dispatcher()

# 3. ПОДКЛЮЧЕНИЕ MIDDLEWARE ДЛЯ ЛОКАЛИЗАЦИИ
# ВЫЗОВ: регистрация L10nMiddleware как внешнего middleware

# Для текстовых сообщений
dp.message.outer_middleware(L10nMiddleware(locale))
# Назначение: добавляет поддержку языков для обычных сообщений

# Для предварительных запросов оплаты
dp.pre_checkout_query.outer_middleware(L10nMiddleware(locale))
# Назначение: локализация сообщений о платежах

# Для callback-запросов от inline-кнопок
dp.callback_query.outer_middleware(L10nMiddleware(locale))
# Назначение: локализация текстов в callback-событиях