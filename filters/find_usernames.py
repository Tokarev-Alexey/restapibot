from typing import Union, Dict, Any

from aiogram.filters import BaseFilter
from aiogram.types import Message


class HasUsernamesFilter(BaseFilter):
    async def __call__(self, message: Message) -> Union[bool, Dict[str, Any]]:
        # Если entities отсутствуют, вернется None,
        # в этом случае считаем, что это пустой список
        entities = message.entities or []

        # Ищем все упоминания и извлекаем их из текста
        # с помощью метода extract_from()
        found_usernames = [
            item.extract_from(message.text) for item in entities
            if item.type == "mention"
        ]

        # Если найдены упоминания, то "передаем" их в обработчик
        # в виде "usernames"
        if len(found_usernames) > 0:
            return {"usernames": found_usernames}
        # Если упоминаний не найдено, возвращаем False
        return False
