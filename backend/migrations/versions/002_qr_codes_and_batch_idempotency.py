"""Add qr_codes table and batch idempotency_key

Revision ID: 002_qr_codes_and_batch_idempotency
Revises: 001_initial_schema
Create Date: 2026-12-07 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '002_qr_codes_and_batch_idempotency'
down_revision = '001_initial_schema'
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    batch_cols = [col['name'] for col in inspector.get_columns('batches')]
    if 'idempotency_key' not in batch_cols:
        op.add_column('batches', sa.Column('idempotency_key', sa.String(length=100), nullable=True))
        op.create_index('ix_batches_idempotency_key', 'batches', ['idempotency_key'], unique=True)

    if not inspector.has_table('qr_codes'):
        op.create_table(
            'qr_codes',
            sa.Column('id', sa.Integer(), primary_key=True, nullable=False),
            sa.Column('qr_code_id', sa.String(length=50), nullable=False),
            sa.Column('batch_id', sa.Integer(), sa.ForeignKey('batches.id'), nullable=False),
            sa.Column('token', sa.String(length=64), nullable=False),
            sa.Column('target_url', sa.String(length=500), nullable=False),
            sa.Column('image_path', sa.String(length=255), nullable=True),
            sa.Column('svg_path', sa.String(length=255), nullable=True),
            sa.Column('status', sa.Enum('ACTIVE', 'REVOKED', 'DISABLED', name='qrstatus'), nullable=False, server_default='ACTIVE'),
            sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
            sa.Column('regenerated_from_id', sa.Integer(), sa.ForeignKey('qr_codes.id'), nullable=True),
            sa.Column('reason', sa.Text(), nullable=True),
            sa.Column('created_by_user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('revoked_by_user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=True),
            sa.Column('revoked_at', sa.DateTime(), nullable=True),
            sa.Column('scan_count', sa.Integer(), nullable=False, server_default='0'),
            sa.Column('last_scanned_at', sa.DateTime(), nullable=True),
            sa.Column('created_at', sa.DateTime(), nullable=False),
            sa.Column('updated_at', sa.DateTime(), nullable=False),
        )
        op.create_index('ix_qr_codes_qr_code_id', 'qr_codes', ['qr_code_id'], unique=True)
        op.create_index('ix_qr_codes_batch_id', 'qr_codes', ['batch_id'], unique=False)
        op.create_index('ix_qr_codes_token', 'qr_codes', ['token'], unique=True)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if inspector.has_table('qr_codes'):
        op.drop_table('qr_codes')
    batch_cols = [col['name'] for col in inspector.get_columns('batches')]
    if 'idempotency_key' in batch_cols:
        op.drop_index('ix_batches_idempotency_key', table_name='batches')
        op.drop_column('batches', 'idempotency_key')
