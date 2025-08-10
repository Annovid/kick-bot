from bot.bot_context import BotContext
from db.models import DBPlayer
from db.session_factory import open_session
from telebot.types import Message
from utils.models import StateMachine, Player

import re
from typing import Optional


def validate_login(login: str) -> Optional[str]:
    """Validates login and returns error message or None"""
    if not login:
        return "Login cannot be empty"
    if len(login) > 12:
        return "Login must be no longer than 12 characters"
    if not re.fullmatch(r'^[a-zA-Z0-9]+$', login):
        return "Login must contain only Latin letters and numbers"
    return None


def validate_name(name: str) -> Optional[str]:
    """Validates name and returns error message or None"""
    if not name:
        return "Name cannot be empty"
    if len(name) > 24:
        return "Name must be no longer than 24 characters"
    if not re.fullmatch(r'^[a-zA-Z0-9 \-]+$', name):
        return "Name must contain only Latin letters, numbers, space or hyphen"
    return None


def type_login(bot_context: BotContext, message: Message) -> StateMachine | None:
    new_login = message.text.strip()

    if error := validate_login(new_login):
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=error,
        )
        return None

    with bot_context.user_config_session(message) as user_config:
        user_config.player_login = new_login
        user_config.state_machine = StateMachine.TYPE_PLAYER_NAME

    bot_context.bot.send_message(
        chat_id=message.chat.id,
        text="Type player name",
    )

    return StateMachine.TYPE_PLAYER_NAME


def type_name(bot_context: BotContext, message: Message) -> StateMachine | None:
    """Handles player name input and creates new player record"""
    new_name = message.text.strip()

    with bot_context.user_config_session(message) as user_config:
        if error := validate_name(new_name):
            bot_context.bot.send_message(
                chat_id=message.chat.id,
                text=error,
            )
            return None

        new_login = user_config.player_login

        new_player = Player(
            login=new_login,
            name=new_name,
            rating=1000,
        )

        try:
            # Save to database
            with open_session() as session:
                DBPlayer.add_player(session=session, player=new_player)

            # Send success message
            bot_context.bot.send_message(
                chat_id=message.chat.id,
                text=f"Player {new_name} (@{new_login}) successfully registered!"
            )
            return StateMachine.MAIN

        except ValueError as e:
            bot_context.bot.send_message(
                chat_id=message.chat.id,
                text=str(e)
            )
            return None