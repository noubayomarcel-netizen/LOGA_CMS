"""initial schema

Revision ID: 318a38f45832
Revises: None
Create Date: 2025-11-17 23:59:00
"""

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '318a38f45832'
down_revision = None   # <-- must be None
branch_labels = None
depends_on = None


def upgrade():
    # Athletes table
    op.create_table(
        'athletes',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(160), nullable=False),
        sa.Column('dob', sa.Date, nullable=True),
        sa.Column('weight_kg', sa.Float, nullable=False),
        sa.Column('sport', sa.String(50), nullable=False),
        sa.Column('level', sa.String(50), nullable=True),
        sa.Column('waiver_signed', sa.Boolean, default=False),
        sa.Column('photo_path', sa.String(255), nullable=True),
        sa.Column('club', sa.String(120), nullable=True),
        sa.Column('notes', sa.Text, nullable=True),
        sa.Column('created_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    # Groups table
    op.create_table(
        'groups',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('sport', sa.String(50), nullable=False),
        sa.Column('label', sa.String(120), nullable=False),
        sa.Column('comp_type', sa.String(20), nullable=False),
    )

    # Group members table
    op.create_table(
        'group_members',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('group_id', sa.Integer, sa.ForeignKey('groups.id'), nullable=False),
        sa.Column('athlete_id', sa.Integer, sa.ForeignKey('athletes.id'), nullable=False),
        sa.Column('position', sa.Integer, nullable=True),
    )

    # Matches table
    op.create_table(
        'matches',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('group_id', sa.Integer, sa.ForeignKey('groups.id'), nullable=False),
        sa.Column('round_name', sa.String(50), nullable=False),
        sa.Column('athlete_red_id', sa.Integer, sa.ForeignKey('athletes.id')),
        sa.Column('athlete_blue_id', sa.Integer, sa.ForeignKey('athletes.id')),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('winner_id', sa.Integer, sa.ForeignKey('athletes.id')),
        sa.Column('order_index', sa.Integer, nullable=True),
        sa.Column('match_number', sa.Integer, nullable=True),
        sa.Column('phase_level', sa.String(50), nullable=True),
        sa.Column('red_score', sa.Integer, default=0),
        sa.Column('blue_score', sa.Integer, default=0),
    )

    # Score events table
    op.create_table(
        'score_events',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('match_id', sa.Integer, sa.ForeignKey('matches.id'), nullable=False),
        sa.Column('athlete_id', sa.Integer, sa.ForeignKey('athletes.id'), nullable=False),
        sa.Column('points', sa.Integer, default=0),
        sa.Column('foul', sa.Integer, default=0),
        sa.Column('phase', sa.String(50), nullable=True),
        sa.Column('timestamp', sa.DateTime, nullable=False, server_default=sa.func.now()),
    )

    # Results table
    op.create_table(
        'results',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('group_id', sa.Integer, sa.ForeignKey('groups.id'), nullable=False),
        sa.Column('athlete_id', sa.Integer, sa.ForeignKey('athletes.id'), nullable=False),
        sa.Column('rank', sa.Integer, nullable=False),
        sa.Column('medal', sa.String(20), nullable=True),
        sa.Column('wins', sa.Integer, default=0),
        sa.Column('losses', sa.Integer, default=0),
        sa.Column('matches', sa.Integer, default=0),
        sa.Column('points', sa.Integer, default=0),
    )


def downgrade():
    op.drop_table('results')
    op.drop_table('score_events')
    op.drop_table('matches')
    op.drop_table('group_members')
    op.drop_table('groups')
    op.drop_table('athletes')
