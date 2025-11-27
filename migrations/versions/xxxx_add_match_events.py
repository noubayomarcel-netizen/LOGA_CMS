"""Add match_events table

Revision ID: a1b2c3d4e5f6
Revises: <previous_revision_id>
Create Date: 2025-11-25 21:20:00
"""

from alembic import op
import sqlalchemy as sa


# Revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = '318a38f45832'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'match_events',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('match_id', sa.Integer(), sa.ForeignKey('matches.id'), nullable=False),
        sa.Column('athlete_id', sa.Integer(), sa.ForeignKey('athletes.id'), nullable=True),
        sa.Column('time', sa.String(length=20), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now())
    )


def downgrade():
    op.drop_table('match_events')
