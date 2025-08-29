"""
API Credit Service - Discord-free version
Monthly credit allocation based on subscription pricing
"""

import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Tuple, Optional
from services.database_service import DatabaseService
from services.database_context_manager import with_db_context, ensure_db_context, with_atomic_transaction
from models import db

logger = logging.getLogger(__name__)

class APICreditService:
    """Service for managing monthly credits for API users"""
    
    def __init__(self, database_service: DatabaseService):
        self.db = database_service
        
        # Credit allocation based on subscription pricing ($0.07 per generation)
        self.subscription_tiers = {
            "super_supporter": {
                "tier_name": "Super Supporter",
                "monthly_credits": 143,     # $10 ÷ $0.07 = 142.86 ≈ 143 credits
                "generation_cost": 1,       # 1 credit per generation
                "monthly_cost": "$10"
            },
            "supporter_plus": {
                "tier_name": "Supporter+",
                "monthly_credits": 71,      # $5 ÷ $0.07 = 71.43 ≈ 71 credits
                "generation_cost": 1,
                "monthly_cost": "$5"
            },
            "supporter": {
                "tier_name": "Supporter",
                "monthly_credits": 57,      # $4 ÷ $0.07 = 57.14 ≈ 57 credits
                "generation_cost": 1,
                "monthly_cost": "$4"
            },
            "free": {
                "tier_name": "Free Creator",
                "monthly_credits": 10,      # Free credits per month
                "generation_cost": 1,
                "monthly_cost": "Free"
            }
        }
        
        logger.info("API Credit Service initialized")
    
    def _get_command_cost(self, command_type: str, user_tier: str = "free") -> int:
        """Get the cost for a specific command type based on user subscription"""
        if command_type == "sticker":
            if user_tier == "free":
                return 1  # Free users pay 1 credit but get limited usage
            else:
                # Subscribed users get reduced cost for stickers
                return 1  # Still 1 credit but represents better value
        else:
            # Standard generation cost
            return 1
    
    def _get_cost_description(self, command_type: str, cost: int) -> str:
        """Get user-friendly description of the cost"""
        if command_type == "sticker":
            return f"Sticker creation costs {cost} credit"
        else:
            return f"Generation costs {cost} credit"
    
    @with_db_context
    def _handle_free_sticker_usage(self, user_id: str, username: str) -> Tuple[bool, str, int]:
        """Handle sticker usage for free tier users with monthly limit"""
        try:
            # Get or create user in database
            db_user = self.db.get_or_create_user(user_id, username)
            
            # Initialize free sticker usage tracking if not exists
            if not hasattr(db_user, 'free_stickers_used_this_month'):
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = self._get_month_start()
                db.session.commit()
            
            # Reset free sticker count if it's a new month
            current_month_start = self._get_month_start()
            if not db_user.free_stickers_reset or current_month_start > db_user.free_stickers_reset:
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = current_month_start
                db.session.commit()
            
            # Check if user has exceeded free tier limit (15 stickers per month)
            free_limit = 15
            used_this_month = db_user.free_stickers_used_this_month or 0
            
            if used_this_month >= free_limit:
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                return False, (
                    f"Free tier sticker limit reached! "
                    f"Used {used_this_month}/{free_limit} free stickers this month. "
                    f"Limit resets in {days_until_reset} days. "
                    f"Subscribe for unlimited stickers at reduced cost."
                ), 0
            
            remaining_free = free_limit - used_this_month
            return True, f"Free sticker creation! {remaining_free - 1} free stickers remaining this month", 0
            
        except Exception as e:
            logger.error(f"Error handling free sticker usage: {e}")
            return False, "Error checking free sticker allowance", 0
    
    def get_user_subscription_tier(self, user_tier: str = "free") -> Dict:
        """Get user's subscription tier"""
        return self.subscription_tiers.get(user_tier, self.subscription_tiers["free"])
    
    def _get_month_start(self, date: datetime = None) -> datetime:
        """Get the start of the current month"""
        if date is None:
            date = datetime.now(timezone.utc)
        result = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if date.tzinfo and not result.tzinfo:
            result = result.replace(tzinfo=date.tzinfo)
        elif not result.tzinfo:
            result = result.replace(tzinfo=timezone.utc)
        return result
    
    def _should_reset_monthly_credits(self, user_record) -> bool:
        """Check if monthly credits should be reset"""
        if not hasattr(user_record, 'monthly_credits_reset') or not user_record.monthly_credits_reset:
            return True
            
        current_month_start = self._get_month_start()
        last_reset_month_start = self._get_month_start(user_record.monthly_credits_reset)
        
        return current_month_start > last_reset_month_start
    
    def _check_daily_login_bonus(self, db_user) -> Tuple[bool, int, str]:
        """Check if user is eligible for daily login bonus"""
        now = datetime.now(timezone.utc)
        today = now.date()
        
        # Check if already claimed today
        last_bonus = getattr(db_user, 'last_daily_bonus', None)
        if last_bonus and last_bonus.date() == today:
            return False, 0, "Already claimed today"
            
        # Calculate streak bonus
        streak = getattr(db_user, 'daily_login_streak', 0) or 0
        
        if streak >= 14:
            bonus = 3  # Premium bonus for 2+ week streaks
            message = f"STREAK MASTER! Day {streak + 1} bonus"
        elif streak >= 7:
            bonus = 2  # Good bonus for 1+ week streaks
            message = f"Week Warrior! Day {streak + 1} bonus"
        elif streak >= 3:
            bonus = 1  # Small bonus for 3+ day streaks
            message = f"Building streak! Day {streak + 1} bonus"
        else:
            bonus = 1  # Base daily bonus
            message = f"Daily login bonus"
            
        return True, bonus, message
    
    @with_db_context 
    def claim_daily_bonus(self, user_id: str, username: str) -> Tuple[bool, str]:
        """Claim daily login bonus and update streak"""
        try:
            db_user = self.db.get_or_create_user(user_id, username)
            
            eligible, bonus_amount, message = self._check_daily_login_bonus(db_user)
            
            if not eligible:
                return False, "Daily bonus already claimed today! Come back tomorrow"
            
            now = datetime.now(timezone.utc)
            yesterday = now - timedelta(days=1)
            
            # Update streak
            last_bonus = getattr(db_user, 'last_daily_bonus', None)
            current_streak = getattr(db_user, 'daily_login_streak', 0) or 0
            
            if last_bonus and last_bonus.date() == yesterday.date():
                # Consecutive day - continue streak
                new_streak = current_streak + 1
            else:
                # Start new streak
                new_streak = 1
                
            # Update user data
            db_user.daily_login_streak = new_streak
            db_user.longest_login_streak = max(getattr(db_user, 'longest_login_streak', 0) or 0, new_streak)
            db_user.last_daily_bonus = now
            
            # Award bonus credits
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - bonus_amount
            db.session.commit()
            
            full_message = f"{message} - Earned {bonus_amount} credits! Current streak: {new_streak} days"
                
            logger.info(f"User {user_id} claimed daily bonus: {bonus_amount} credits, streak: {new_streak}")
            return True, full_message
            
        except Exception as e:
            logger.error(f"Error claiming daily bonus: {e}")
            return False, "Error claiming daily bonus. Please try again!"
    
    @with_db_context
    def get_user_credits_info(self, user_id: str, username: str, user_tier: str = "free") -> Dict:
        """Get comprehensive monthly credit information for a user"""
        try:
            # Get subscription tier
            tier_info = self.get_user_subscription_tier(user_tier)
            
            # Get or create user in database
            db_user = self.db.get_or_create_user(user_id, username)
            
            now = datetime.now(timezone.utc)
            current_month_start = self._get_month_start(now)
            
            # Initialize monthly credit tracking if not exists
            if not hasattr(db_user, 'monthly_credits_used'):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                db.session.commit()
            
            # Reset monthly credits if it's a new month
            if self._should_reset_monthly_credits(db_user):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                db.session.commit()
                logger.info(f"Reset monthly credits for user {user_id}")
            
            # Calculate remaining credits
            monthly_allowance = tier_info["monthly_credits"]
            used_this_month = db_user.monthly_credits_used or 0
            remaining_credits = max(0, monthly_allowance - used_this_month)
            
            # Calculate next reset (first day of next month)
            next_month = current_month_start + timedelta(days=32)
            next_reset = self._get_month_start(next_month)
            
            return {
                "tier": tier_info,
                "monthly_allowance": monthly_allowance,
                "used_this_month": used_this_month,
                "remaining": remaining_credits,
                "reset_date": db_user.monthly_credits_reset,
                "next_reset": next_reset,
                "has_credits": remaining_credits > 0
            }
            
        except Exception as e:
            logger.error(f"Error getting credit info for user {user_id}: {e}")
            return self._get_default_credits_info()
    
    def _get_default_credits_info(self) -> Dict:
        """Return safe defaults for free tier"""
        tier_info = self.subscription_tiers["free"]
        return {
            "tier": tier_info,
            "monthly_allowance": 10,
            "used_this_month": 0,
            "remaining": 10,
            "reset_date": datetime.now(timezone.utc),
            "next_reset": self._get_month_start(datetime.now(timezone.utc) + timedelta(days=32)),
            "has_credits": True
        }
    
    def can_afford_generation(self, user_id: str, username: str, command_type: str = "standard", user_tier: str = "free") -> Tuple[bool, str, int]:
        """Check if user can afford an image generation"""
        try:
            cost = self._get_command_cost(command_type, user_tier)
            
            # Get user's credit information
            credit_info = self.get_user_credits_info(user_id, username, user_tier)
            tier = credit_info["tier"]
            remaining = credit_info["remaining"]
            
            # Check if user has credits available
            if remaining >= cost:
                cost_desc = self._get_cost_description(command_type, cost)
                return True, f"{cost_desc}, you have {remaining} remaining", cost
            
            # Special handling for sticker command on free tier when no credits
            if command_type == "sticker" and tier["tier_name"] == "Free Creator":
                return self._handle_free_sticker_usage(user_id, username)
            
            # User doesn't have enough credits
            tier_name = tier["tier_name"]
            monthly_cost = tier["monthly_cost"]
            
            if tier_name == "Free Creator":
                next_reset = credit_info["next_reset"]
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                message = (
                    f"You've used your {credit_info['monthly_allowance']} monthly credits! "
                    f"More ways to earn FREE credits: Daily login bonuses, achievements, referrals. "
                    f"Ready to create without limits? Subscribe for more credits. "
                    f"Your credits reset in {days_until_reset} days!"
                )
                return False, message, cost
            else:
                next_reset = credit_info["next_reset"]
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                return False, (
                    f"No credits remaining this month! "
                    f"{tier_name} ({monthly_cost}/month): {credit_info['used_this_month']}/{credit_info['monthly_allowance']} used. "
                    f"Credits reset in {days_until_reset} days."
                ), cost
                    
        except Exception as e:
            logger.error(f"Error checking generation affordability: {e}")
            return False, "Error checking credits", 1
    
    @with_atomic_transaction
    def deduct_credits(self, user_id: str, username: str, command_type: str = "standard", user_tier: str = "free") -> Tuple[bool, str]:
        """Deduct credits for an image generation"""
        try:
            cost = self._get_command_cost(command_type, user_tier)
            
            db_user = self.db.get_or_create_user(user_id, username)
            
            # Handle free tier sticker usage separately
            if command_type == "sticker":
                tier_info = self.get_user_subscription_tier(user_tier)
                if tier_info["tier_name"] == "Free Creator":
                    # Increment free sticker usage counter
                    if not hasattr(db_user, 'free_stickers_used_this_month'):
                        db_user.free_stickers_used_this_month = 0
                    db_user.free_stickers_used_this_month = (db_user.free_stickers_used_this_month or 0) + 1
                    logger.info(f"Free tier user {user_id} used 1 free sticker. Total used: {db_user.free_stickers_used_this_month}")
                    return True, ""
            
            # Deduct credits from database for paid users or standard commands
            if cost > 0:
                db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) + cost
            
            # Track generation
            if command_type != "sticker":
                total_gens = getattr(db_user, 'total_generations', 0) or 0
                db_user.total_generations = total_gens + 1
            
            if cost > 0:
                remaining = self.get_user_credits_info(user_id, username, user_tier)["remaining"]
                logger.info(f"Deducted {cost} credit from user {user_id} for {command_type}. {remaining} remaining.")
            else:
                logger.info(f"User {user_id} used free {command_type} service.")
            
            return True, ""
            
        except Exception as e:
            logger.error(f"Error deducting credits: {e}")
            return False, ""
    
    @with_atomic_transaction
    def refund_credits(self, user_id: str, username: str, command_type: str = "standard", user_tier: str = "free") -> bool:
        """Refund credits when image generation fails"""
        try:
            cost = self._get_command_cost(command_type, user_tier)
            
            if cost <= 0:
                return True  # Nothing to refund
            
            db_user = self.db.get_or_create_user(user_id, username)
            
            # Handle free tier sticker refunds separately
            if command_type == "sticker":
                tier_info = self.get_user_subscription_tier(user_tier)
                if tier_info["tier_name"] == "Free Creator":
                    # Decrement free sticker usage counter
                    if hasattr(db_user, 'free_stickers_used_this_month') and db_user.free_stickers_used_this_month > 0:
                        db_user.free_stickers_used_this_month = (db_user.free_stickers_used_this_month or 0) - 1
                        logger.info(f"Refunded free sticker for user {user_id}. Total used: {db_user.free_stickers_used_this_month}")
                    return True
            
            # Refund credits by reducing used credits
            db_user.monthly_credits_used = (db_user.monthly_credits_used or 0) - cost
            
            logger.info(f"Refunded {cost} credit to user {user_id} for failed {command_type}")
            return True
            
        except Exception as e:
            logger.error(f"Error refunding credits: {e}")
            return False
    
    @with_atomic_transaction
    def atomic_check_and_deduct_credits(self, user_id: str, username: str, command_type: str = "standard", user_tier: str = "free") -> Tuple[bool, str, int]:
        """
        Atomically check if user can afford generation AND deduct credits in single transaction
        
        Returns:
            Tuple of (success, message, cost)
        """
        try:
            cost = self._get_command_cost(command_type, user_tier)
            
            # Get user's current credit information
            db_user = self.db.get_or_create_user(user_id, username)
            
            # Initialize monthly credit tracking if not exists
            now = datetime.now(timezone.utc)
            current_month_start = self._get_month_start(now)
            
            if not hasattr(db_user, 'monthly_credits_used') or db_user.monthly_credits_used is None:
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
            
            # Reset monthly credits if it's a new month
            if self._should_reset_monthly_credits(db_user):
                db_user.monthly_credits_used = 0
                db_user.monthly_credits_reset = current_month_start
                logger.info(f"Reset monthly credits for user {user_id}")
            
            # Get subscription tier and calculate remaining credits
            tier_info = self.get_user_subscription_tier(user_tier)
            monthly_allowance = tier_info["monthly_credits"]
            used_this_month = db_user.monthly_credits_used or 0
            remaining_credits = max(0, monthly_allowance - used_this_month)
            
            # Special handling for free tier stickers
            if command_type == "sticker" and tier_info["tier_name"] == "Free Creator":
                return self._atomic_handle_free_sticker_usage(db_user, user_id, username)
            
            # ATOMIC CHECK: Verify user has enough credits
            if remaining_credits < cost:
                # User doesn't have enough credits
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - now).days
                
                if tier_info["tier_name"] == "Free Creator":
                    message = (
                        f"You've used your {monthly_allowance} monthly credits! "
                        f"Earn more through daily bonuses, achievements, or referrals. "
                        f"Subscribe for unlimited creation. Credits reset in {days_until_reset} days!"
                    )
                else:
                    message = (
                        f"No credits remaining this month! "
                        f"{tier_info['tier_name']} ({tier_info['monthly_cost']}/month): {used_this_month}/{monthly_allowance} used. "
                        f"Credits reset in {days_until_reset} days."
                    )
                
                return False, message, cost
            
            # ATOMIC DEDUCT: User has enough credits, deduct them NOW
            db_user.monthly_credits_used = used_this_month + cost
            
            # Track generation
            if command_type != "sticker":
                total_gens = getattr(db_user, 'total_generations', 0) or 0
                db_user.total_generations = total_gens + 1
            
            remaining_after = remaining_credits - cost
            success_message = f"Deducted {cost} credit. {remaining_after} remaining."
                
            logger.info(f"Atomically deducted {cost} credit from user {user_id} for {command_type}. {remaining_after} remaining.")
            return True, success_message, cost
            
        except Exception as e:
            logger.error(f"Error in atomic credit check and deduct: {e}")
            return False, "Error processing credits", 1
    
    def _atomic_handle_free_sticker_usage(self, db_user, user_id: str, username: str) -> Tuple[bool, str, int]:
        """Handle sticker usage for free tier users atomically"""
        try:
            # Initialize free sticker usage tracking if not exists
            if not hasattr(db_user, 'free_stickers_used_this_month'):
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = self._get_month_start()
            
            # Reset free sticker count if it's a new month
            current_month_start = self._get_month_start()
            if not db_user.free_stickers_reset or current_month_start > db_user.free_stickers_reset:
                db_user.free_stickers_used_this_month = 0
                db_user.free_stickers_reset = current_month_start
            
            # Check if user has exceeded free tier limit
            free_limit = 15
            used_this_month = db_user.free_stickers_used_this_month or 0
            
            if used_this_month >= free_limit:
                next_reset = current_month_start + timedelta(days=32)
                next_reset = self._get_month_start(next_reset)
                days_until_reset = (next_reset - datetime.now(timezone.utc)).days
                
                message = (
                    f"Free tier sticker limit reached! "
                    f"Used {used_this_month}/{free_limit} free stickers this month. "
                    f"Limit resets in {days_until_reset} days. "
                    f"Subscribe for unlimited stickers at reduced cost."
                )
                return False, message, 0
            
            # ATOMIC DEDUCT: Increment free sticker usage
            db_user.free_stickers_used_this_month = used_this_month + 1
            remaining_free = free_limit - (used_this_month + 1)
            
            logger.info(f"Atomically used free sticker for user {user_id}. {remaining_free} remaining.")
            return True, f"Free sticker created! {remaining_free} free stickers remaining this month", 0
            
        except Exception as e:
            logger.error(f"Error handling atomic free sticker usage: {e}")
            return False, "Error checking free sticker allowance", 0