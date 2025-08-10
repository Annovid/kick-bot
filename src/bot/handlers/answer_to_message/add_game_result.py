import re
import time
from datetime import datetime

from bot.bot_context import BotContext, extended_message_handler
from telebot.types import Message

from db.models import DBPlayer, DBGameResult
from db.session_factory import open_session
from utils.custom_logger import logger
from utils.general import parse_id
from utils.models import StateMachine, Player


def extract_player_login(user_input: str):
    if user_input.startswith('/'):
        user_input = user_input[1:]
    return user_input


def pretty_print_all_players(all_players: list[Player]):
    res = "All players:\n"
    for player in all_players:
        res += f"/{player.login} {player.name} {player.rating}\n"
    return res


def register_handlers(bot_context: BotContext):
    message_handler = extended_message_handler(bot_context.bot.message_handler)

    @message_handler(commands=['add_game_result'])
    def add_game_result(message: Message):
        with open_session() as session:
            all_players: list[Player] = DBPlayer.get_all_players(session=session)
        text = "Type login of the second player from the first team.\n"
        text += pretty_print_all_players(all_players)
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=text,
        )
        with bot_context.user_config_session(message) as user_config:
            user_config.state = StateMachine.TYPE_PLAYER_11



def type_player_11(bot_context: BotContext, message: Message) -> StateMachine | None:
    with open_session() as session:
        all_players: list[Player] = DBPlayer.get_all_players(session=session)
    player_login = extract_player_login(message.text)
    if player_login not in {p.login for p in all_players}:
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=f"There is not player {player_login}",
        )
    with bot_context.user_config_session(message) as user_config:
        user_config.player_11 = player_login
    text = "Type login of the second player from the first team.\n"
    text += pretty_print_all_players(all_players)
    bot_context.bot.send_message(
        chat_id=message.chat.id,
        text=text,
    )
    return StateMachine.TYPE_PLAYER_12


def type_player_12(bot_context: BotContext, message: Message) -> StateMachine | None:
    with open_session() as session:
        all_players: list[Player] = DBPlayer.get_all_players(session=session)
    player_login = extract_player_login(message.text)

    if player_login not in {p.login for p in all_players}:
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=f"There is no player {player_login}",
        )
        return None
    with bot_context.user_config_session(message) as user_config:
        user_config.player_12 = player_login

    text = "Type login of the first player from the second team.\n"
    text += pretty_print_all_players(all_players)
    bot_context.bot.send_message(
        chat_id=message.chat.id,
        text=text,
    )
    return StateMachine.TYPE_PLAYER_21


def type_player_21(bot_context: BotContext, message: Message) -> StateMachine | None:
    with open_session() as session:
        all_players: list[Player] = DBPlayer.get_all_players(session=session)
    player_login = extract_player_login(message.text)

    if player_login not in {p.login for p in all_players}:
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=f"There is no player {player_login}",
        )
        return None

    with bot_context.user_config_session(message) as user_config:
        user_config.player_21 = player_login
        user_config.state_machine = StateMachine.TYPE_PLAYER_22

    text = "Type login of the second player from the second team.\n"
    text += pretty_print_all_players(all_players)
    bot_context.bot.send_message(
        chat_id=message.chat.id,
        text=text,
    )
    return StateMachine.TYPE_PLAYER_22


def type_player_22(bot_context: BotContext, message: Message) -> StateMachine | None:
    with bot_context.user_config_session(message) as cfg:
        team1 = f"{cfg.player_11} & {cfg.player_12}"
        team2 = f"{cfg.player_21} & {cfg.player_22}"

    text = f"Match setup:\nTeam 1: {team1}\nTeam 2: {team2}\n"
    text += "Type score. For example: '8:6'"

    bot_context.bot.send_message(
        chat_id=message.chat.id,
        text=text,
    )
    return StateMachine.TYPE_SCORE

def type_score(bot_context: BotContext, message: Message) -> StateMachine | None:
    """Process match score input and update player ratings"""
    try:
        # Parse score input (expected format "X:Y")
        score_str = message.text.strip()
        if not re.fullmatch(r'^\d+:\d+$', score_str):
            raise ValueError("Invalid score format. Use 'X:Y' format (e.g. '5:3')")

        score1, score2 = map(int, score_str.split(':'))
        if score1 == score2:
            raise ValueError("Scores cannot be equal - there must be a winner")

        with open_session() as session:
            all_players = DBPlayer.get_all_players(session)
        players = {
            p.login: p
            for p in all_players
        }

        with bot_context.user_config_session(message) as cfg, open_session() as session:
            # Determine winner and update ratings
            winner_multiplier = 5
            loser_multiplier = -5

            if score1 > score2:  # Team 1 won
                DBPlayer.change_rating(session, cfg.player_11, winner_multiplier)
                DBPlayer.change_rating(session, cfg.player_12, winner_multiplier)
                DBPlayer.change_rating(session, cfg.player_21, loser_multiplier)
                DBPlayer.change_rating(session, cfg.player_22, loser_multiplier)
            else:  # Team 2 won
                DBPlayer.change_rating(session, cfg.player_21, winner_multiplier)
                DBPlayer.change_rating(session, cfg.player_22, winner_multiplier)
                DBPlayer.change_rating(session, cfg.player_11, loser_multiplier)
                DBPlayer.change_rating(session, cfg.player_12, loser_multiplier)

            # Create game result record
            game_result = DBGameResult(
                id=int(time.time()),
                first_team=f"{cfg.player_11};{cfg.player_12}",
                second_team=f"{cfg.player_21};{cfg.player_22}",
                result=score_str,
            )

            # Save all changes
            session.add(game_result)
            session.commit()

            winner = f"{cfg.player_11} & {cfg.player_12}" if score1 > score2 else f"{cfg.player_21} & {cfg.player_22}"
            bot_context.bot.send_message(
                chat_id=message.chat.id,
                text=f"Match recorded!\n"
                     f"Winner: {winner}\n"
                     f"Score: {score1}:{score2}\n\n"
                     f"Ratings updated (+5 for winners, -5 for losers)",
            )

        return StateMachine.MAIN

    except ValueError as e:
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text=f"Error: {str(e)}\nPlease enter score again in 'X:Y' format",
        )
        return None
    except Exception as e:
        logger.error(f"Error processing score: {str(e)}")
        bot_context.bot.send_message(
            chat_id=message.chat.id,
            text="An error occurred while processing the score. Please try again.",
        )
        return None
