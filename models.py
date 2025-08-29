"""
Database models for AI Image API
Persistent storage for user sessions, images, and queries
"""

import os
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, LargeBinary, JSON
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

class User(db.Model, UserMixin):
    """User model to track API users with authentication"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(String(100), unique=True, nullable=False, index=True)  # Changed from discord_id
    username = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_active = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_login = Column(DateTime, nullable=True)
    
    # User preferences
    preferred_aspect_ratio = Column(String(10), default='16:9')
    rate_limit_count = Column(Integer, default=0)
    rate_limit_reset = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Monthly subscription credits
    monthly_credits_used = Column(Integer, default=0)
    monthly_credits_reset = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Free tier sticker usage tracking
    free_stickers_used_this_month = Column(Integer, default=0)
    free_stickers_reset = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Weekly bonus tracking for new users
    weekly_bonus_claimed_count = Column(Integer, default=0)  # How many weekly bonuses claimed
    last_weekly_bonus_claim = Column(DateTime, default=None)  # When last weekly bonus was claimed
    
    # Daily engagement tracking
    daily_login_streak = Column(Integer, default=0)  # Current consecutive daily logins
    longest_login_streak = Column(Integer, default=0)  # Longest streak achieved
    last_daily_bonus = Column(DateTime, default=None)  # Last daily bonus claim
    total_generations = Column(Integer, default=0)  # Lifetime generations count
    
    # Achievement tracking
    achievements_earned = Column(JSON, default=list)  # List of achievement IDs earned
    first_generation_bonus = Column(Boolean, default=False)  # One-time bonus for first generation
    
    # Referral system
    referred_by = Column(String(100), default=None)  # User ID of referrer (changed from discord_id)
    referral_count = Column(Integer, default=0)  # How many users they've referred
    referral_bonus_credits = Column(Integer, default=0)  # Credits earned from referrals
    referral_code = Column(String(10), unique=True, default=None)  # User's unique referral code
    
    def set_password(self, password):
        """Hash and set the user's password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the provided password matches the stored hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return the user ID as a string for Flask-Login"""
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.username}:{self.user_id}>'

class Session(db.Model):
    """Session model for persistent user sessions"""
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True)
    session_key = Column(String(50), unique=True, nullable=False, index=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = Column(String(100), nullable=False, index=True)  # Changed from channel_id
    
    # Session state
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.utcnow())
    last_activity = Column(DateTime, default=lambda: datetime.utcnow())
    expires_at = Column(DateTime, nullable=False)
    
    # Session data
    original_prompt = Column(Text)
    generation_count = Column(Integer, default=0)
    current_image_id = Column(Integer, db.ForeignKey('images.id'), nullable=True)
    
    # OpenAI/AI service data
    response_id = Column(String(100))
    conversation_context = Column(JSON)  # Store conversation history
    
    def __repr__(self):
        return f'<Session {self.session_key}>'
    
    @property
    def is_expired(self):
        return datetime.utcnow() > self.expires_at

class Image(db.Model):
    """Image model to store generated images and metadata"""
    __tablename__ = 'images'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = Column(Integer, db.ForeignKey('sessions.id'), nullable=True)
    
    # Image data
    image_data = Column(LargeBinary, nullable=False)
    thumbnail_data = Column(LargeBinary, nullable=True)
    
    # Metadata
    prompt = Column(Text, nullable=False)
    aspect_ratio = Column(String(10), nullable=False)
    generation_model = Column(String(50), nullable=True)
    generation_params = Column(JSON)
    
    # File info
    file_size = Column(Integer, nullable=False)
    file_format = Column(String(10), default='PNG')
    file_path = Column(String(500), nullable=True)  # Path to stored file if saved to disk
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Status
    is_deleted = Column(Boolean, default=False)
    deletion_reason = Column(String(100), nullable=True)
    
    def __repr__(self):
        return f'<Image {self.id}:{self.prompt[:50]}>'

class Sticker(db.Model):
    """Sticker model to store generated stickers"""
    __tablename__ = 'stickers'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Sticker data
    sticker_data = Column(LargeBinary, nullable=False)
    thumbnail_data = Column(LargeBinary, nullable=True)
    
    # Metadata
    original_prompt = Column(Text, nullable=False)
    sticker_type = Column(String(20), nullable=False)  # 'free' or 'premium'
    generation_model = Column(String(50), nullable=True)
    generation_params = Column(JSON)
    
    # File info
    file_size = Column(Integer, nullable=False)
    file_format = Column(String(10), default='PNG')
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Status
    is_deleted = Column(Boolean, default=False)
    deletion_reason = Column(String(100), nullable=True)
    
    def __repr__(self):
        return f'<Sticker {self.id}:{self.original_prompt[:50]}>'

class UserQuery(db.Model):
    """Track user queries and interactions for analytics"""
    __tablename__ = 'user_queries'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = Column(String(100), nullable=False)  # Changed from channel_id
    
    # Query details
    query_type = Column(String(50), nullable=False)  # 'image_generation', 'image_editing', 'sticker_creation'
    prompt = Column(Text, nullable=False)
    aspect_ratio = Column(String(10), nullable=True)
    
    # Result tracking
    success = Column(Boolean, nullable=False)
    error_message = Column(Text, nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    
    # Credits used
    credits_used = Column(Integer, default=0)
    credit_type = Column(String(20), nullable=True)  # 'free', 'premium', 'bonus'
    
    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<UserQuery {self.id}:{self.query_type}>'

class RateLimit(db.Model):
    """Rate limiting data for users"""
    __tablename__ = 'rate_limits'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Rate limiting
    request_count = Column(Integer, default=0)
    window_start = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    window_duration_minutes = Column(Integer, default=10)
    max_requests = Column(Integer, default=3)
    
    # Status
    is_blocked = Column(Boolean, default=False)
    blocked_until = Column(DateTime)
    last_request = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<RateLimit {self.user_id}:{self.request_count}/{self.max_requests}>'

class ContentViolation(db.Model):
    """Content safety violations for persistent tracking and enforcement"""
    __tablename__ = 'content_violations'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Violation details
    api_user_id = Column(String(100), nullable=False, index=True)  # Changed from discord_user_id
    prompt = Column(Text, nullable=False)  # The violating prompt
    prompt_hash = Column(String(64), nullable=False, index=True)  # SHA256 hash for deduplication
    
    # Violation analysis
    violation_type = Column(String(50), nullable=False)  # profanity, hate_crime, extremism, etc.
    severity = Column(String(20), nullable=False)  # minor, moderate, severe, critical
    severity_score = Column(Integer, nullable=False)  # Numeric severity (0-10)
    confidence = Column(Integer, nullable=False)  # Confidence percentage (0-100)
    
    # Detection details
    threat_categories = Column(JSON)  # List of detected threat types
    reinforced_threats = Column(JSON)  # Reinforced threat analysis details
    analysis_summary = Column(JSON)  # Complete analysis summary
    
    # Enforcement tracking
    action_taken = Column(String(20), default='warning')  # warning, suspension, ban
    is_appealed = Column(Boolean, default=False)
    appeal_status = Column(String(20), default=None)  # pending, approved, denied
    appeal_notes = Column(Text)
    
    # Timing
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def __repr__(self):
        return f'<ContentViolation {self.id}:{self.api_user_id}:{self.violation_type}>'

class UserSuspension(db.Model):
    """User suspension tracking for content safety enforcement"""
    __tablename__ = 'user_suspensions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Suspension details
    api_user_id = Column(String(100), nullable=False, index=True)  # Changed from discord_user_id
    suspension_type = Column(String(20), nullable=False)  # temporary, permanent
    suspension_reason = Column(String(100), nullable=False)  # violation_count, hate_crime, etc.
    
    # Violation history
    total_violations = Column(Integer, nullable=False)
    severe_violations = Column(Integer, default=0)
    critical_violations = Column(Integer, default=0)
    violation_ids = Column(JSON)  # List of violation IDs that led to suspension
    
    # Timing
    suspended_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    suspended_until = Column(DateTime, nullable=True)  # NULL for permanent bans
    lifted_at = Column(DateTime, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    lifted_by = Column(String(100), nullable=True)  # Admin who lifted the suspension
    lift_reason = Column(Text, nullable=True)
    
    def __repr__(self):
        return f'<UserSuspension {self.id}:{self.api_user_id}:{self.suspension_type}>'
    
    @property
    def is_expired(self):
        """Check if temporary suspension has expired"""
        if self.suspension_type == 'permanent':
            return False
        if self.suspended_until is None:
            return False
        return datetime.now(timezone.utc) > self.suspended_until