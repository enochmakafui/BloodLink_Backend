"""add optional area to donor and hospital profiles

Revision ID: b7f2c8a91d34
Revises: a1c4d9e7b2f0
Create Date: 2026-12-03 20:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = 'b7f2c8a91d34'
down_revision = 'a1c4d9e7b2f0'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('donor_profiles', sa.Column('area', sa.String(length=80), nullable=True))
    op.add_column('hospital_profiles', sa.Column('area', sa.String(length=80), nullable=True))


def downgrade():
    op.drop_column('hospital_profiles', 'area')
    op.drop_column('donor_profiles', 'area')
