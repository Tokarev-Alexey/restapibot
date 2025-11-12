from enum import StrEnum, auto
from functools import lru_cache
from os import environ
from tomllib import load
from typing import Type, TypeVar

from pydantic import BaseModel, SecretStr, field_validator

# Создаем обобщенный тип для конфигурации, ограниченный классами BaseModel
ConfigType = TypeVar("ConfigType", bound=BaseModel)


# Перечисление для типов рендереров логов
class LogRenderer(StrEnum):
    JSON = auto()  # JSON формат для логов
    CONSOLE = auto()  # Консольный формат для логов


# Конфигурация бота - МОДЕЛЬ ДАННЫХ (ничего не вызывает)
class BotConfig(BaseModel):
    token: SecretStr  # Токен бота (секретная строка)
    owners: list  # Список владельцев бота


# Конфигурация логирования - МОДЕЛЬ ДАННЫХ (ничего не вызывает)
class LogConfig(BaseModel):
    show_datetime: bool  # Показывать дату и время в логах
    datetime_format: str  # Формат даты и времени
    show_debug_logs: bool  # Показывать debug-логи
    time_in_utc: bool  # Использовать UTC время
    use_colors_in_console: bool  # Использовать цвета в консоли
    renderer: LogRenderer  # Тип рендерера логов

    # Валидатор для приведения значения рендерера к нижнему регистру
    @field_validator('renderer', mode="before")
    @classmethod
    def log_renderer_to_lower(cls, v: str):
        return v.lower()


# Основной класс конфигурации приложения - МОДЕЛЬ ДАННЫХ (ничего не вызывает)
class Config(BaseModel):
    bot: BotConfig  # Конфигурация бота


# Кэшируемая функция для парсинга TOML файла конфигурации
# ВЫЗЫВАЕТ: встроенные функции open(), load()
# ВЫЗЫВАЕТСЯ: из get_config()
@lru_cache
def parse_config_file() -> dict:
    # Проверяем, есть ли переменная окружения, переопределяющая путь к файлу конфигурации
    if environ.get('CONFIG_FILE_PATH') is not None:
        file_path = environ.get('CONFIG_FILE_PATH')  # переопределенное имя файла конфигурации
    else:
        file_path = "config.toml"  # имя файла конфигурации по умолчанию

    if file_path is None:
        error = "Не удалось найти файл настроек"
        raise ValueError(error)

    # Парсим конфигурацию как TOML
    with open(file_path, "rb") as file:
        config_data = load(file)
    return config_data


# Кэшируемая функция для получения конкретной секции конфигурации
# ВЫЗЫВАЕТ: parse_config_file(), model.model_validate()
# ВЫЗЫВАЕТСЯ: из внешнего кода (основной программы)
@lru_cache
def get_config(model: Type[ConfigType], root_key: str) -> ConfigType:
    # Получаем все данные конфигурации
    config_dict = parse_config_file()  # ВЫЗОВ parse_config_file()

    # Проверяем наличие запрашиваемой секции
    if root_key not in config_dict:
        error = f"Ключ {root_key} не найден"
        raise ValueError(error)

    # Валидируем и возвращаем конфигурацию указанной модели
    return model.model_validate(config_dict[root_key])  # ВЫЗОВ метода Pydantic модели