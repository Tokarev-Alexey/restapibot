import asyncio

import structlog
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# ИМПОРТ: функции и модели из config_reader.py
from config_reader import get_config, BotConfig, LogConfig
# ИМПОРТ: функция настройки логирования из logs.py
from logs import get_structlog_config
from structlog.typing import FilteringBoundLogger

# ИМПОРТ: диспетчер и обработчики
from dispatcher import dp
import handlers  # ИМПОРТ: регистрация всех обработчиков


# ОСНОВНАЯ АСИНХРОННАЯ ФУНКЦИЯ - точка входа в приложение
async def main():
    # 1. ИНИЦИАЛИЗАЦИЯ ЛОГИРОВАНИЯ
    # ВЫЗОВ: get_config() из config_reader.py
    log_config: LogConfig = get_config(model=LogConfig, root_key="logs")
    # ВЫЗОВ: get_structlog_config() из logs.py
    structlog.configure(**get_structlog_config(log_config))

    # 2. ПОЛУЧЕНИЕ КОНФИГУРАЦИИ БОТА
    # ВЫЗОВ: get_config() из config_reader.py
    bot_config: BotConfig = get_config(model=BotConfig, root_key="bot")

    # 3. СОЗДАНИЕ ОБЪЕКТА БОТА
    bot = Bot(
        token=bot_config.token.get_secret_value(), # ВЫЗОВ: get_secret_value() для безопасного получения токена
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML  # Установка HTML парсера для сообщений
        )
    )

    # 4. ЗАПУСК ЛОГГЕРА И ЛОГИРОВАНИЕ СТАРТА
    # ВЫЗОВ: structlog.get_logger()
    logger: FilteringBoundLogger = structlog.get_logger()
    # ВЫЗОВ: асинхронного логирования
    await logger.ainfo("Starting the bot...")

    # 5. ЗАПУСК ОПРОСА (POLLING) БОТА
    try:
        # ВЫЗОВ: start_polling() диспетчера aiogram
        await dp.start_polling(bot, skip_updates=False)
    finally:
        # 6. ЗАКРЫТИЕ СЕССИИ (ВСЕГДА ВЫПОЛНЯЕТСЯ)
        # ВЫЗОВ: закрытия сессии бота
        await bot.session.close()


# ТОЧКА ВХОДА В ПРОГРАММУ
if __name__ == "__main__":
    # ВЫЗОВ: asyncio.run() для запуска асинхронной функции
    asyncio.run(main())