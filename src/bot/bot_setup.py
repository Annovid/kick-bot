from bot.bot_context import bot_context
from bot.handlers import general, players, feedback, game_results
from bot.handlers.answer_to_message import manager as answer_to_message_manager, add_game_result
from utils.custom_logger import logger


# Registering handlers
logger.debug('Registering all handlers...')
general.register_handlers(bot_context)
players.register_handlers(bot_context)
add_game_result.register_handlers(bot_context)
feedback.register_handlers(bot_context)
answer_to_message_manager.register_handlers(bot_context)
logger.info('All handlers registered successfully.')
