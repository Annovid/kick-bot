from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = '0002'
down_revision: Union[str, None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create tournaments table
    op.create_table(
        'players',
        sa.Column('login', sa.String, primary_key=True),
        sa.Column('name', sa.String, nullable=False),
        sa.Column('rating', sa.Integer, nullable=False),
    )

    # Create subscriptions table
    op.create_table(
        'games',
        sa.Column('id', sa.Integer, primary_key=True, autoincrement=True),
        sa.Column('first_team', sa.String, nullable=False),
        sa.Column('second_team', sa.String, nullable=False),
        sa.Column('result', sa.String, nullable=False),
    )


def downgrade() -> None:
    op.drop_table('players')
    op.drop_table('games')