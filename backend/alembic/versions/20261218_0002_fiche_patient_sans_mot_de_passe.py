"""Fiche patient sans mot de passe : créée par le secrétariat au téléphone (US22).

utilisateur.mot_de_passe_hash devient facultatif. Une fiche sans mot de passe ne permet pas de se
connecter ; elle devient un compte quand le patient s'inscrit en ligne avec la même adresse e-mail
et le même numéro de téléphone.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-18 09:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0002'
down_revision: Union[str, Sequence[str], None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    is_sqlite = bind.dialect.name == "sqlite"
    if is_sqlite:
        # Hors transaction : SQLite ignore PRAGMA foreign_keys dans une transaction
        bind.exec_driver_sql("PRAGMA foreign_keys=OFF")
    try:
        with op.batch_alter_table('utilisateur') as table:
            table.alter_column('mot_de_passe_hash', existing_type=sa.String(length=255), nullable=True)
    finally:
        if is_sqlite:
            bind.exec_driver_sql("PRAGMA foreign_keys=ON")


def downgrade() -> None:
    """Refusé par la base s'il reste des fiches sans mot de passe : leur en donner un avant de revenir en arrière."""
    bind = op.get_bind()
    is_sqlite = bind.dialect.name == "sqlite"
    if is_sqlite:
        bind.exec_driver_sql("PRAGMA foreign_keys=OFF")
    try:
        with op.batch_alter_table('utilisateur') as table:
            table.alter_column('mot_de_passe_hash', existing_type=sa.String(length=255), nullable=False)
    finally:
        if is_sqlite:
            bind.exec_driver_sql("PRAGMA foreign_keys=ON")