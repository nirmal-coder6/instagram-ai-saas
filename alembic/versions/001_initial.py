"""Initial migration - create all tables

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('username', sa.String(100), nullable=True),
        sa.Column('hashed_password', sa.String(255), nullable=True),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('role', sa.String(20), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)

    # Instagram accounts table
    op.create_table(
        'instagram_accounts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('instagram_user_id', sa.String(100), nullable=True),
        sa.Column('username', sa.String(255), nullable=False),
        sa.Column('access_token', sa.Text(), nullable=True),
        sa.Column('page_access_token', sa.Text(), nullable=True),
        sa.Column('page_id', sa.String(100), nullable=True),
        sa.Column('profile_picture_url', sa.Text(), nullable=True),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('follower_count', sa.Integer(), nullable=True, default=0),
        sa.Column('following_count', sa.Integer(), nullable=True, default=0),
        sa.Column('media_count', sa.Integer(), nullable=True, default=0),
        sa.Column('is_verified', sa.Boolean(), nullable=True, default=False),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_instagram_accounts_id', 'instagram_accounts', ['id'])
    op.create_index('ix_instagram_accounts_instagram_user_id', 'instagram_accounts', ['instagram_user_id'], unique=True)

    # AI prompts table
    op.create_table(
        'ai_prompts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('system_prompt', sa.Text(), nullable=False),
        sa.Column('user_prompt_template', sa.Text(), nullable=True),
        sa.Column('model', sa.String(100), nullable=True),
        sa.Column('temperature', sa.Float(), nullable=True, default=0.7),
        sa.Column('max_tokens', sa.Integer(), nullable=True, default=500),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('usage_count', sa.Integer(), nullable=True, default=0),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_ai_prompts_id', 'ai_prompts', ['id'])

    # Conversations table
    op.create_table(
        'conversations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('instagram_account_id', sa.Integer(), nullable=False),
        sa.Column('instagram_conversation_id', sa.String(100), nullable=True),
        sa.Column('instagram_user_id', sa.String(100), nullable=False),
        sa.Column('instagram_username', sa.String(255), nullable=True),
        sa.Column('status', sa.String(20), nullable=True, default='active'),
        sa.Column('lead_status', sa.String(20), nullable=True, default='new'),
        sa.Column('lead_score', sa.Float(), nullable=True, default=0.0),
        sa.Column('tags', sa.JSON(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('last_message_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['instagram_account_id'], ['instagram_accounts.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_conversations_id', 'conversations', ['id'])
    op.create_index('ix_conversations_instagram_conversation_id', 'conversations', ['instagram_conversation_id'], unique=True)

    # Messages table
    op.create_table(
        'messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('instagram_message_id', sa.String(100), nullable=True),
        sa.Column('message_type', sa.String(50), nullable=True),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('from_user', sa.Boolean(), nullable=False),
        sa.Column('is_automated', sa.Boolean(), nullable=True, default=False),
        sa.Column('ai_response', sa.Boolean(), nullable=True, default=False),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_messages_id', 'messages', ['id'])
    op.create_index('ix_messages_instagram_message_id', 'messages', ['instagram_message_id'], unique=True)

    # Campaigns table
    op.create_table(
        'campaigns',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('instagram_account_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('target_audience', sa.JSON(), nullable=True),
        sa.Column('message_template', sa.Text(), nullable=True),
        sa.Column('scheduled_count', sa.Integer(), nullable=True, default=0),
        sa.Column('sent_count', sa.Integer(), nullable=True, default=0),
        sa.Column('delivered_count', sa.Integer(), nullable=True, default=0),
        sa.Column('opened_count', sa.Integer(), nullable=True, default=0),
        sa.Column('replied_count', sa.Integer(), nullable=True, default=0),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('ended_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['instagram_account_id'], ['instagram_accounts.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_campaigns_id', 'campaigns', ['id'])

    # Automations table
    op.create_table(
        'automations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('instagram_account_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('automation_type', sa.String(50), nullable=False),
        sa.Column('trigger_keywords', sa.JSON(), nullable=True),
        sa.Column('response_template', sa.Text(), nullable=True),
        sa.Column('ai_prompt_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('priority', sa.Integer(), nullable=True, default=0),
        sa.Column('usage_count', sa.Integer(), nullable=True, default=0),
        sa.Column('last_triggered_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['instagram_account_id'], ['instagram_accounts.id']),
        sa.ForeignKeyConstraint(['ai_prompt_id'], ['ai_prompts.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_automations_id', 'automations', ['id'])

    # Leads table
    op.create_table(
        'leads',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=True),
        sa.Column('instagram_user_id', sa.String(100), nullable=False),
        sa.Column('username', sa.String(255), nullable=True),
        sa.Column('status', sa.String(20), nullable=True, default='new'),
        sa.Column('score', sa.Float(), nullable=True, default=0.0),
        sa.Column('qualifications', sa.JSON(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('assigned_to', sa.Integer(), nullable=True),
        sa.Column('converted_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id']),
        sa.ForeignKeyConstraint(['assigned_to'], ['users.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_leads_id', 'leads', ['id'])
    op.create_index('ix_leads_instagram_user_id', 'leads', ['instagram_user_id'])

    # Webhook logs table
    op.create_table(
        'webhook_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('webhook_type', sa.String(50), nullable=True),
        sa.Column('payload', sa.JSON(), nullable=True),
        sa.Column('headers', sa.JSON(), nullable=True),
        sa.Column('signature_valid', sa.Boolean(), nullable=True),
        sa.Column('processed', sa.Boolean(), nullable=True, default=False),
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_webhook_logs_id', 'webhook_logs', ['id'])

    # AI logs table
    op.create_table(
        'ai_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=True),
        sa.Column('message_id', sa.Integer(), nullable=True),
        sa.Column('prompt_id', sa.Integer(), nullable=True),
        sa.Column('prompt_text', sa.Text(), nullable=True),
        sa.Column('response_text', sa.Text(), nullable=True),
        sa.Column('model', sa.String(100), nullable=True),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('max_tokens', sa.Integer(), nullable=True),
        sa.Column('input_tokens', sa.Integer(), nullable=True),
        sa.Column('output_tokens', sa.Integer(), nullable=True),
        sa.Column('latency_ms', sa.Integer(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id']),
        sa.ForeignKeyConstraint(['message_id'], ['messages.id']),
        sa.ForeignKeyConstraint(['prompt_id'], ['ai_prompts.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_ai_logs_id', 'ai_logs', ['id'])

    # Conversation memories table
    op.create_table(
        'conversation_memories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('memory_type', sa.String(50), nullable=True),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_conversation_memories_id', 'conversation_memories', ['id'])


def downgrade() -> None:
    op.drop_table('conversation_memories')
    op.drop_table('ai_logs')
    op.drop_table('webhook_logs')
    op.drop_table('leads')
    op.drop_table('automations')
    op.drop_table('campaigns')
    op.drop_table('messages')
    op.drop_table('conversations')
    op.drop_table('ai_prompts')
    op.drop_table('instagram_accounts')
    op.drop_table('users')