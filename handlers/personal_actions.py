import structlog
from aiogram import Router, F, Bot
from aiogram.client.session import aiohttp
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message, LabeledPrice, PreCheckoutQuery, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from fluent.runtime import FluentLocalization

from keyboards.confirm import get_confirm_kb

# Declare router
router = Router()
router.message.filter(F.chat.type == "private")

# Declare logger
logger = structlog.get_logger()

# Declare handlers
@router.message(Command("start"))
async def cmd_owner_hello(message: Message, l10n: FluentLocalization):
    await message.answer(l10n.format_value("hello-msg"))


# Here is some example content types command ...
@router.message(F.content_type.in_({'photo', 'video'}))
async def cmd_media_react_bot(message: Message, l10n: FluentLocalization):
    await message.reply(l10n.format_value("media-msg"))


@router.message(Command("settings"))
async def cmd_settings(message: Message):
    keyboard = get_confirm_kb()

    await message.answer(
        "Вы уверены, что хотите изменить настройки?",
        reply_markup=keyboard
    )