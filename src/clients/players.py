from typing import List, Optional

from db.models import Player
from db.session_factory import open_session


class PlayerServiceDB:
    """
    Сервис для работы с игроками напрямую через базу данных.
    """

    def get_all_players(self) -> List[Player]:
        """Получить список всех игроков"""
        with open_session() as session:
            return session.query(Player).all()

    def get_player(self, login: str) -> Optional[Player]:
        """Получить игрока по логину"""
        with open_session() as session:
            return session.query(Player).filter_by(login=login).first()

    def add_player(self, login: str, name: str, rating: int = 1000) -> Optional[Player]:
        """
        Добавить нового игрока.
        Возвращает добавленного игрока или None, если такой уже есть.
        """
        with open_session() as session:
            existing = session.query(Player).filter_by(login=login).first()
            if existing:
                return None
            new_player = Player(login=login, name=name, rating=rating)
            session.add(new_player)
            session.commit()
            return new_player
