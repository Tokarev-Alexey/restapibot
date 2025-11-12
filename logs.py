import logging
from json import dumps

import structlog
from structlog import WriteLoggerFactory

from config_reader import LogConfig, LogRenderer


def get_structlog_config(log_config: LogConfig) -> dict:
    """
    Получить конфигурацию для structlog
    :param log_config: объект LogConfig с параметрами логирования
    :return: словарь с конфигурацией structlog
    """

    # Показывать логи уровня debug?
    if log_config.show_debug_logs is True:
        min_level = logging.DEBUG
    else:
        min_level = logging.INFO

    return {
        "processors": get_processors(log_config),
        "cache_logger_on_first_use": True,
        "wrapper_class": structlog.make_filtering_bound_logger(min_level),
        "logger_factory": WriteLoggerFactory()
    }


def get_processors(log_config: LogConfig) -> list:
    """
    Возвращает список процессоров для structlog
    :param log_config: объект LogConfig с параметрами логирования
    :return: список процессоров для structlog
    """
    def custom_json_serializer(data, *args, **kwargs):
        """
        Кастомный сериализатор JSON-объектов
        """
        result = dict()

        if log_config.show_datetime is True:
            result["timestamp"] = data.pop("timestamp")

        # Следующие два ключа идут в этом порядке
        for key in ("level", "event"):
            if key in data:
                result[key] = data.pop(key)

        # Оставшиеся ключи выводятся "как есть"
        # (обычно в алфавитном порядке)
        result.update(**data)
        return dumps(result, default=str)

    processors = list()

    # В некоторых случаях нет необходимости выводить временную метку,
    # потому что она уже добавлена внешней службой, такой как systemd
    if log_config.show_datetime is True:
        processors.append(structlog.processors.TimeStamper(
            fmt=log_config.datetime_format,
            utc=log_config.time_in_utc
            )
        )

    # Всегда добавляем уровень логирования
    processors.append(structlog.processors.add_log_level)

    # Выбор рендерера: JSON или для вывода в терминал
    if log_config.renderer == LogRenderer.JSON:
        processors.append(structlog.processors.JSONRenderer(serializer=custom_json_serializer))
    else:
        processors.append(structlog.dev.ConsoleRenderer(
            # Можно отключить цвета в логах
            colors=log_config.use_colors_in_console,
            # Можно убрать отступы в уровнях, т.е. вместо
            # [info   ] Какой-то информационный лог
            # [warning] Какой-то предупреждающий лог
            # будет
            # [info] Какой-то информационный лог
            # [warning] Какой-то предупреждающий лог
            pad_level=True
        ))
    return processors
