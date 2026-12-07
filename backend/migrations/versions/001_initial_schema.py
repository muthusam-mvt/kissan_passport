"""Initial database migration for Kisan Passport

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-21 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Tables are dynamically created or managed by Base.metadata.create_all()
    # and this revision serves as the Alembic baseline.
    pass

def downgrade() -> None:
    pass
