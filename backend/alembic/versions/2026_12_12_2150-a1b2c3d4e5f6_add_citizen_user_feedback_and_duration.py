"""add_citizen_user_feedback_and_duration

Revision ID: a1b2c3d4e5f6
Revises: 1432dd075506
Create Date: 2026-12-12 21:50:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = '1432dd075506'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table('complaints') as batch_op:
        batch_op.add_column(sa.Column('citizen_user_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('duration', sa.String(length=50), nullable=True))
        batch_op.create_index(op.f('ix_complaints_citizen_user_id'), ['citizen_user_id'], unique=False)
        batch_op.create_foreign_key(
            'fk_complaints_citizen_user_id_users',
            'users',
            ['citizen_user_id'],
            ['id'],
            ondelete='SET NULL',
        )

    op.create_table(
        'complaint_feedbacks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('complaint_id', sa.String(length=36), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('rating', sa.Integer(), nullable=False),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['complaint_id'], ['complaints.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('complaint_id'),
    )
    op.create_index(op.f('ix_complaint_feedbacks_complaint_id'), 'complaint_feedbacks', ['complaint_id'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_complaint_feedbacks_complaint_id'), table_name='complaint_feedbacks')
    op.drop_table('complaint_feedbacks')

    with op.batch_alter_table('complaints') as batch_op:
        batch_op.drop_constraint('fk_complaints_citizen_user_id_users', type_='foreignkey')
        batch_op.drop_index(op.f('ix_complaints_citizen_user_id'))
        batch_op.drop_column('duration')
        batch_op.drop_column('citizen_user_id')
