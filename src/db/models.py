import sqlalchemy as sa
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session

from utils.models import UserConfig, Player, GameResult
from utils.settings import settings

engine = sa.create_engine(settings.DB_URL)

Base = declarative_base()


class DBUserConfig(Base):
    __tablename__ = 'user_configs'

    id: int = sa.Column(sa.Integer, primary_key=True)
    config: dict = sa.Column(sa.JSON, nullable=False)

    @classmethod
    def get_all(cls, session: Session) -> list[UserConfig]:
        """Возвращает список всех конфигураций пользователей."""
        db_res: list['DBUserConfig'] = session.query(cls).all()  # noqa
        return [UserConfig.from_dict(db_config.config) for db_config in db_res]

    @classmethod
    def get_by_id(cls, session: Session, user_id: int) -> 'DBUserConfig | None':
        """Возвращает объект DBUserConfig по ID, если он существует."""
        return session.query(cls).filter_by(id=user_id).first()

    @classmethod
    def save_config(cls, user_config: UserConfig, session: Session) -> None:
        """Сохраняет или обновляет конфигурацию пользователя в базе данных."""
        # Попытка получить существующую конфигурацию DBUserConfig
        db_user_config = cls.get_by_id(session=session, user_id=user_config.id)

        if db_user_config:
            # Если конфигурация существует, обновляем поле config
            db_user_config.config = user_config.to_dict()
        else:
            # Если конфигурации нет, создаем новую запись DBUserConfig
            db_user_config = DBUserConfig(
                id=user_config.id, config=user_config.to_dict()
            )
            session.add(db_user_config)

        session.commit()


class DBPlayer(Base):
    __tablename__ = 'players'

    login = sa.Column(sa.String, primary_key=True)
    name = sa.Column(sa.String, nullable=False)
    rating = sa.Column(sa.Integer, nullable=False, default=1000)

    def to_model(self) -> Player:
        return Player(login=self.login, name=self.name, rating=self.rating)

    @classmethod
    def from_model(cls, model: Player) -> 'DBPlayer':
        return cls(login=model.login, name=model.name, rating=model.rating)

    @classmethod
    def get_all_players(cls, session: sa.orm.Session) -> list[Player]:
        """Получить список всех игроков из базы данных"""
        db_players = session.query(cls).all()
        return [player.to_model() for player in db_players]

    @classmethod
    def add_player(cls, session: sa.orm.Session, player: Player) -> Player:
        """
        Добавить нового игрока в базу данных
        Возвращает добавленного игрока (в виде модели)
        """
        db_player = cls.from_model(player)
        session.add(db_player)
        try:
            session.commit()
            return db_player.to_model()
        except sa.exc.IntegrityError:
            session.rollback()
            raise ValueError(f"Player with login {player.login} already exists")


    @classmethod
    def change_rating(cls, session: sa.orm.Session, player_login: str, delta: int) -> None:
        db_player = session.get(cls, player_login)
        if not db_player:
            raise ValueError(f"Player with login {player_login} not found")

        try:
            db_player.rating += delta
            session.commit()
        except sa.exc.SQLAlchemyError as e:
            session.rollback()
            raise ValueError(f"Failed to update rating: {str(e)}")


class DBGameResult(Base):
    __tablename__ = 'game_results'

    id = sa.Column(sa.Integer, primary_key=True, autoincrement=True)
    first_team = sa.Column(sa.String, nullable=False)
    second_team = sa.Column(sa.String, nullable=False)
    result = sa.Column(sa.String, nullable=False)

    def to_model(self) -> GameResult:
        return GameResult(
            id=self.id,
            first_team=self.first_team,
            second_team=self.second_team,
            result=self.result
        )

    @classmethod
    def from_model(cls, model: GameResult) -> 'DBGameResult':
        return cls(
            first_team=model.first_team,
            second_team=model.second_team,
            result=model.result
        )

