"""Schéma initial : les 10 tables du modèle de données (ticket SC-18).

Voir docs/base-de-donnees/mcd-mld.md pour le MCD, le MLD et les règles de gestion portées
par les contraintes, dont l'anti-double réservation uq_rendez_vous_creneau_actif (RG05, BNF06).

Revision ID: 0001
Revises:
Create Date: 2026-12-04 23:48:07

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Crée les tables, dans l'ordre des clés étrangères."""
    op.create_table('role',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('code', sa.Enum('patient', 'medecin', 'secretaire', 'admin', name='code_role', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('libelle', sa.String(length=50), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_role')),
    sa.UniqueConstraint('code', name=op.f('uq_role_code'))
    )
    op.create_table('specialite',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('nom', sa.String(length=100), nullable=False),
    sa.Column('slug', sa.String(length=100), nullable=False),
    sa.Column('active', sa.Boolean(), server_default='1', nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_specialite')),
    sa.UniqueConstraint('nom', name=op.f('uq_specialite_nom')),
    sa.UniqueConstraint('slug', name=op.f('uq_specialite_slug'))
    )
    op.create_table('utilisateur',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('email', sa.String(length=255), nullable=False),
    sa.Column('mot_de_passe_hash', sa.String(length=255), nullable=False),
    sa.Column('nom', sa.String(length=100), nullable=False),
    sa.Column('prenom', sa.String(length=100), nullable=False),
    sa.Column('telephone', sa.String(length=20), nullable=True),
    sa.Column('role_id', sa.Integer(), nullable=False),
    sa.Column('actif', sa.Boolean(), server_default='1', nullable=False),
    sa.Column('cree_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.Column('modifie_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.ForeignKeyConstraint(['role_id'], ['role.id'], name=op.f('fk_utilisateur_role_id_role')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_utilisateur')),
    sa.UniqueConstraint('email', name=op.f('uq_utilisateur_email'))
    )
    with op.batch_alter_table('utilisateur', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_utilisateur_role_id'), ['role_id'], unique=False)

    op.create_table('medecin',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('utilisateur_id', sa.Integer(), nullable=False),
    sa.Column('presentation', sa.Text(), nullable=True),
    sa.Column('photo_url', sa.String(length=255), nullable=True),
    sa.Column('duree_creneau_minutes', sa.Integer(), server_default='30', nullable=False),
    sa.CheckConstraint('duree_creneau_minutes > 0', name=op.f('ck_medecin_duree_creneau_positive')),
    sa.ForeignKeyConstraint(['utilisateur_id'], ['utilisateur.id'], name=op.f('fk_medecin_utilisateur_id_utilisateur'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_medecin')),
    sa.UniqueConstraint('utilisateur_id', name=op.f('uq_medecin_utilisateur_id'))
    )
    op.create_table('patient',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('utilisateur_id', sa.Integer(), nullable=False),
    sa.Column('consentement_donnees_le', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['utilisateur_id'], ['utilisateur.id'], name=op.f('fk_patient_utilisateur_id_utilisateur'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_patient')),
    sa.UniqueConstraint('utilisateur_id', name=op.f('uq_patient_utilisateur_id'))
    )
    op.create_table('horaire',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('medecin_id', sa.Integer(), nullable=False),
    sa.Column('jour_semaine', sa.SmallInteger(), nullable=False),
    sa.Column('heure_debut', sa.Time(), nullable=False),
    sa.Column('heure_fin', sa.Time(), nullable=False),
    sa.CheckConstraint('heure_debut < heure_fin', name=op.f('ck_horaire_debut_avant_fin')),
    sa.CheckConstraint('jour_semaine BETWEEN 0 AND 6', name=op.f('ck_horaire_jour_semaine_valide')),
    sa.ForeignKeyConstraint(['medecin_id'], ['medecin.id'], name=op.f('fk_horaire_medecin_id_medecin'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_horaire'))
    )
    with op.batch_alter_table('horaire', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_horaire_medecin_id'), ['medecin_id'], unique=False)

    op.create_table('indisponibilite',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('medecin_id', sa.Integer(), nullable=False),
    sa.Column('debut', sa.DateTime(), nullable=False),
    sa.Column('fin', sa.DateTime(), nullable=False),
    sa.Column('motif', sa.Enum('conges', 'reunion', 'formation', 'garde', name='motif_indisponibilite', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('commentaire', sa.String(length=255), nullable=True),
    sa.Column('cree_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.Column('modifie_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.CheckConstraint('debut < fin', name=op.f('ck_indisponibilite_debut_avant_fin')),
    sa.ForeignKeyConstraint(['medecin_id'], ['medecin.id'], name=op.f('fk_indisponibilite_medecin_id_medecin'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_indisponibilite'))
    )
    with op.batch_alter_table('indisponibilite', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_indisponibilite_medecin_id'), ['medecin_id'], unique=False)

    op.create_table('medecin_specialite',
    sa.Column('medecin_id', sa.Integer(), nullable=False),
    sa.Column('specialite_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['medecin_id'], ['medecin.id'], name=op.f('fk_medecin_specialite_medecin_id_medecin'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['specialite_id'], ['specialite.id'], name=op.f('fk_medecin_specialite_specialite_id_specialite'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('medecin_id', 'specialite_id', name=op.f('pk_medecin_specialite'))
    )
    op.create_table('rendez_vous',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('patient_id', sa.Integer(), nullable=False),
    sa.Column('medecin_id', sa.Integer(), nullable=False),
    sa.Column('date_heure', sa.DateTime(), nullable=False),
    sa.Column('duree_minutes', sa.Integer(), nullable=False),
    sa.Column('motif', sa.String(length=200), nullable=False),
    sa.Column('statut', sa.Enum('a_venir', 'termine', 'annule', 'absent', name='statut_rendez_vous', native_enum=False, create_constraint=True, length=20), server_default='a_venir', nullable=False),
    sa.Column('actif', sa.Boolean(), server_default='1', nullable=True),
    sa.Column('cree_par_id', sa.Integer(), nullable=False),
    sa.Column('cree_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.Column('modifie_le', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.CheckConstraint("(statut = 'annule' AND actif IS NULL) OR (statut <> 'annule' AND actif = 1)", name=op.f('ck_rendez_vous_actif_selon_statut')),
    sa.CheckConstraint('duree_minutes > 0', name=op.f('ck_rendez_vous_duree_positive')),
    sa.ForeignKeyConstraint(['cree_par_id'], ['utilisateur.id'], name=op.f('fk_rendez_vous_cree_par_id_utilisateur'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['medecin_id'], ['medecin.id'], name=op.f('fk_rendez_vous_medecin_id_medecin'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['patient_id'], ['patient.id'], name=op.f('fk_rendez_vous_patient_id_patient'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_rendez_vous')),
    sa.UniqueConstraint('medecin_id', 'date_heure', 'actif', name='uq_rendez_vous_creneau_actif')
    )
    with op.batch_alter_table('rendez_vous', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_rendez_vous_medecin_id'), ['medecin_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_rendez_vous_patient_id'), ['patient_id'], unique=False)

    op.create_table('journal_audit',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('action', sa.Enum('creation', 'modification', 'annulation', name='action_audit', native_enum=False, create_constraint=True, length=20), nullable=False),
    sa.Column('rendez_vous_id', sa.Integer(), nullable=False),
    sa.Column('auteur_id', sa.Integer(), nullable=False),
    sa.Column('date_heure', sa.DateTime(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
    sa.Column('ancienne_valeur', sa.JSON(), nullable=True),
    sa.Column('nouvelle_valeur', sa.JSON(), nullable=True),
    sa.ForeignKeyConstraint(['auteur_id'], ['utilisateur.id'], name=op.f('fk_journal_audit_auteur_id_utilisateur'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['rendez_vous_id'], ['rendez_vous.id'], name=op.f('fk_journal_audit_rendez_vous_id_rendez_vous'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_journal_audit'))
    )
    with op.batch_alter_table('journal_audit', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_journal_audit_auteur_id'), ['auteur_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_journal_audit_rendez_vous_id'), ['rendez_vous_id'], unique=False)



def downgrade() -> None:
    """Supprime les tables, dans l'ordre inverse (leurs index partent avec elles).

    On ne supprime pas les index un par un : MySQL refuse de retirer un index
    qui sert à une clé étrangère.
    """
    for table in (
        "journal_audit",
        "rendez_vous",
        "medecin_specialite",
        "indisponibilite",
        "horaire",
        "patient",
        "medecin",
        "utilisateur",
        "specialite",
        "role",
    ):
        op.drop_table(table)
