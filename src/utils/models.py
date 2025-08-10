import datetime
import enum
from dataclasses import dataclass, field
from typing import Any

from utils.custom_logger import logger


class StateMachine(enum.Enum):
    MAIN = 'MAIN_STATE'
    TYPE_PLAYER_LOGIN = 'ADD_PLAYER_LOGIN'
    TYPE_PLAYER_NAME = 'ADD_PLAYER_NAME'
    TYPE_PLAYER_11 = 'TYPE_PLAYER_11'
    TYPE_PLAYER_12 = 'TYPE_PLAYER_12'
    TYPE_PLAYER_21 = 'TYPE_PLAYER_21'
    TYPE_PLAYER_22 = 'TYPE_PLAYER_22'
    TYPE_SCORE = 'TYPE_SCORE'

    def to_dict(self):
        """Сериализация ENUM в словарь."""
        return {'state': self.value}

    @classmethod
    def from_dict(cls, state_dict):
        """Десериализация из словаря обратно в ENUM."""
        return cls(state_dict['state'])


@dataclass
class UserConfig:
    id: int
    state: StateMachine = StateMachine.MAIN
    player_login: str | None = ''
    player_name: str | None = ''
    player_11: str | None = ''
    player_12: str | None = ''
    player_21: str | None = ''
    player_22: str | None = ''

    # TODO: убрать костыль
    def to_dict(self) -> dict[str, Any]:
        """Конвертирует объект в словарь."""
        return {
            'id': self.id,
            'state_machine': self.state.value,
            'player_login': self.player_login,
            'player_name': self.player_name,
            'player_11': self.player_11,
            'player_12': self.player_12,
            'player_21': self.player_21,
            'player_22': self.player_22,
        }

    @classmethod
    def from_dict(cls, user_config_dict: dict[str, Any]) -> 'UserConfig':
        """Инициализирует объект из словаря."""
        return UserConfig(
            id=user_config_dict['id'],
            state=StateMachine(user_config_dict['state_machine']),
            player_login=user_config_dict.get('player_login'),
            player_name=user_config_dict.get('player_name'),
            player_11=user_config_dict.get('player_11'),
            player_12=user_config_dict.get('player_12'),
            player_21=user_config_dict.get('player_21'),
            player_22=user_config_dict.get('player_22'),
        )


@dataclass
class DateRange:
    date_from: datetime.date
    date_to: datetime.date

    def __init__(
        self,
        date_from: datetime.date | None = None,
        date_to: datetime.date | None = None,
    ):
        date_today = datetime.date.today()
        logger.info(f'Current date (today): {date_today}')
        self.date_from = date_from if date_from is not None else date_today
        self.date_to = (
            date_to if date_to else self.date_from + datetime.timedelta(days=1)
        )

    @classmethod
    def from_ints(cls, days_from: int = 0, days_to: int = 0):
        date_from = datetime.date.today() + datetime.timedelta(days=days_from)
        date_to = datetime.date.today() + datetime.timedelta(days=days_to)
        return DateRange(
            date_from=date_from,
            date_to=date_to,
        )


@dataclass
class Player:
    login: str
    name: str
    rating: int = 1000

    def __repr__(self):
        return (
            f'Player('
            f'login={self.login}, '
            f'name={self.name}, '
            f'rating={self.rating}, '
            f')'
        )

    def __post_init__(self):
        if not self.login:
            raise TypeError(f'Invalid login')

    def __str__(self):
        return self.__repr__()

    def to_readable_plain_short(self):
        lines = [
            f'Login: {self.login}',
            f'Name: {self.name}',
            f'Rating: {self.rating}' if self.rating is not None else '',
        ]
        return '\n'.join(filter(bool, lines))

@dataclass
class GameResult:
    id: int
    first_team: str
    second_team: str
    result: str

    def __repr__(self):
        return (
            f'Game('
            f'id={self.id}, '
            f'first_team={self.first_team}, '
            f'second_team={self.second_team}, '
            f'result={self.result}'
            f')'
        )

    def __str__(self):
        return self.__repr__()

    def to_readable_plain_short(self):
        return (
            f'Game ID: {self.id}\n'
            f'{self.first_team} vs {self.second_team}\n'
            f'Result: {self.result}'
        )
