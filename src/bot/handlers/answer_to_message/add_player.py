from bot.bot_context import BotContext
from db.models import DBPlayer
from db.session_factory import open_session
from parsers.players_parser import PlayersParser
from telebot.types import Message
from utils.custom_logger import logger
from utils.general import parse_id, get_valid_initials
from utils.models import StateMachine, Player

import re
from typing import Optional


def validate_login(login: str) -> Optional[str]:
    """Проверяет логин и возвращает сообщение об ошибке или None"""
    if not login:
        return "Логин не может быть пустым"
    if len(login) > 12:
        return "Логин должен быть не длиннее 12 символов"
    if not re.fullmatch(r'^[a-zA-Z0-9]+$', login):
        return "Логин должен содержать только латинские буквы и цифры"
    return None


def validate_name(name: str) -> Optional[str]:
    """Проверяет имя и возвращает сообщение об ошибке или None"""
    if not name:
        return "Имя не может быть пустым"
    if len(name) > 24:
        return "Имя должно быть не длиннее 24 символов"
    if not re.fullmatch(r'^[a-zA-Z0-9 \-]+$', name):
        return "Имя должно содержать только латинские буквы, цифры, пробел или дефис"
    return None


def type_login(bot_context: BotContext, message: Message) -> StateMachine | None:
    new_login = message.text.strip()

    if error := validate_login(new_login):
        bot_context.reply(message.chat.id, error)
        return None  # Остаемся в текущем состоянии

    with bot_context.user_config_session(message) as user_config:
        user_config.player_login = new_login
        user_config.state_machine = StateMachine.TYPE_PLAYER_NAME
    return StateMachine.TYPE_PLAYER_NAME


def type_name(bot_context: BotContext, message: Message) -> StateMachine | None:
    new_name = message.text.strip()

    with bot_context.user_config_session(message) as user_config:
        if error := validate_name(new_name):
            bot_context.reply(message.chat.id, error)
            return None  # Остаемся в текущем состоянии

        new_login = user_config.player_login
        new_player = Player(
            login=new_login,
            name=new_name,
            rating=1000,
        )

        try:
            with open_session() as session:
                DBPlayer.add_player(session=session, player=new_player)
            return StateMachine.MAIN_MENU
        except ValueError as e:
            bot_context.reply(message.chat.id, str(e))
            return None