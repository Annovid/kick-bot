from telebot.types import Message

from bot.bot_context import BotContext, extended_message_handler
from utils.models import StateMachine


def register_handlers(bot_context: BotContext):
    message_handler = extended_message_handler(bot_context.bot.message_handler)

    @message_handler(commands=['add_player'])
    def add_player(message: Message):
        bot_context.bot.reply_to(
            message,
            "Enter the new player's login. "
            "It must contain only Latin letters and digits, without special characters or spaces."
        )
        with bot_context.user_config_session(message) as user_config:
            user_config.state = StateMachine.TYPE_PLAYER_LOGIN
