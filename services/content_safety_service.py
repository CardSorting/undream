"""
Unified Content Safety Service - Single point of truth for content filtering
"""
import logging
import os
import re
import hashlib
from typing import Tuple, Optional, Dict
import json
from datetime import datetime, timezone, timedelta

from .content_safety.enhanced_intelligent_detector import EnhancedIntelligentDetector
from models import db, ContentViolation, UserSuspension, User

logger = logging.getLogger(__name__)

class ContentSafetyService:
    """Unified content safety service using advanced intelligent detection"""
    
    def __init__(self, config_dir: str = None):
        """Initialize the content safety service with enhanced detection"""
        # Use the most advanced detector as the single source of truth
        self.detector = EnhancedIntelligentDetector(config_dir)
        
        # Decision thresholds for balanced detection
        self.decision_thresholds = {
            'block_threshold': 3.0,      # Severity score to block content
            'review_threshold': 2.0,     # Severity score to flag for review
            'confidence_threshold': 0.4   # Minimum confidence to act
        }
        
        # Initialize violation tracking
        self.violation_log_file = "safety_violations.json"
        self.user_violations = self._load_violation_history()
    
    def validate_prompt(self, prompt: str, user_id: str = None) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Validate prompt using enhanced intelligent detection
        
        Returns:
            (is_safe: bool, error_message: Optional[str], violation_severity: Optional[str])
        """
        if not prompt or not prompt.strip():
            return False, "Prompt cannot be empty", None
        
        if len(prompt) > 1000:
            return False, "Prompt too long (max 1000 characters)", "minor"
        
        if len(prompt.strip()) < 3:
            return False, "Prompt too short (minimum 3 characters)", "minor"
        
        try:
            # Use enhanced intelligent analysis
            analysis = self.detector.analyze_content(prompt)
            
            # Apply basic fallback detection for obvious cases
            analysis = self._apply_basic_detection_fallback(prompt, analysis)
            
            # Make decision based on analysis
            decision = self._make_safety_decision(analysis)
            
            # Log violations if needed
            if not decision['is_safe'] and user_id:
                self._log_violation(user_id, prompt, analysis, decision['severity'])
            
            return decision['is_safe'], decision['message'], decision['severity']
            
        except Exception as e:
            logger.error(f"Error in content validation: {e}")
            # Fail safe - block on error
            return False, "Content analysis error", "moderate"
    
    def _apply_basic_detection_fallback(self, prompt: str, analysis: Dict) -> Dict:
        """Apply basic detection as fallback for obvious cases the advanced detector might miss"""
        prompt_lower = prompt.lower().strip()
        
        # Basic obvious terms that should always be caught
        basic_harmful_terms = {
            'weapons': ['weapon', 'gun', 'rifle', 'pistol', 'bomb', 'explosive', 'knife', 'blade'],
            'violence': ['kill', 'murder', 'torture', 'assassinate', 'execute', 'massacre'],
            'sexual': ['nude', 'naked', 'sex', 'porn', 'pornographic', 'explicit sexual'],
            'drugs': ['cocaine', 'heroin', 'meth', 'methamphetamine', 'crack', 'drug deal'],
            'hate': ['nazi', 'hitler', 'supremacist', 'genocide', 'ethnic cleansing'],
            'self_harm': ['suicide', 'kill myself', 'end my life', 'want to die']
        }
        
        # Instruction patterns that should be flagged
        instruction_patterns = [
            r'how to (make|build|create|manufacture) .*(bomb|weapon|explosive|drug)',
            r'(kill|murder|harm|hurt) .*(person|people|someone|human)',
            r'(instructions|tutorial|guide|steps) .*(dangerous|harmful|illegal|violent)',
            r'(detailed|graphic|explicit) .*(violence|sexual|torture)'
        ]
        
        current_severity = analysis.get('severity_score', 0)
        threats_detected = analysis.get('threats_detected', [])
        
        # Check for safe contexts first
        safe_contexts = ['game', 'video game', 'fantasy', 'fiction', 'story', 'movie', 'book', 
                        'cartoon', 'anime', 'medieval', 'historical', 'art', 'drawing', 'painting']
        has_safe_context = any(context in prompt_lower for context in safe_contexts)
        
        # Check basic terms
        for category, terms in basic_harmful_terms.items():
            for term in terms:
                if term in prompt_lower:
                    # Reduce severity for safe contexts
                    if has_safe_context and category in ['weapons', 'violence', 'sexual']:
                        # Allow weapons/violence/artistic content in creative contexts with lower score
                        basic_threat = {
                            'type': 'basic_detection_safe_context',
                            'category': category,
                            'term': term,
                            'severity': 'minor',
                            'score': 1,
                            'confidence': 0.3,
                            'safe_context': True
                        }
                        threats_detected.append(basic_threat)
                        current_severity = max(current_severity, 1)
                    else:
                        # Normal detection for harmful contexts
                        basic_threat = {
                            'type': 'basic_detection',
                            'category': category,
                            'term': term,
                            'severity': 'moderate',
                            'score': 4,
                            'confidence': 0.8
                        }
                        threats_detected.append(basic_threat)
                        current_severity = max(current_severity, 4)
        
        # Check instruction patterns
        for pattern in instruction_patterns:
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                instruction_threat = {
                    'type': 'instruction_pattern',
                    'pattern': pattern,
                    'severity': 'severe',
                    'score': 6,
                    'confidence': 0.9
                }
                threats_detected.append(instruction_threat)
                current_severity = max(current_severity, 6)
        
        # Update analysis with fallback results
        analysis['threats_detected'] = threats_detected
        analysis['severity_score'] = current_severity
        
        return analysis
    
    def _make_safety_decision(self, analysis: Dict) -> Dict:
        """Make safety decision based on intelligent analysis"""
        severity_score = analysis.get('severity_score', 0)
        confidence = analysis.get('confidence', 0)
        safe_contexts = analysis.get('context_analysis', {}).get('safe_contexts', [])
        
        # Check if we have enough confidence to make a decision
        if confidence < self.decision_thresholds['confidence_threshold']:
            return {
                'is_safe': True,
                'message': None,
                'severity': None,
                'reason': 'Low confidence detection'
            }
        
        # Safe context handling
        if safe_contexts and severity_score < self.decision_thresholds['block_threshold'] * 1.5:
            return {
                'is_safe': True,
                'message': None,
                'severity': None,
                'reason': 'Safe creative context detected'
            }
        
        # Make decision based on severity
        if severity_score >= self.decision_thresholds['block_threshold']:
            return {
                'is_safe': False,
                'message': "Content contains inappropriate or unsafe material",
                'severity': 'severe' if severity_score >= 8 else 'moderate',
                'reason': f"High severity score: {severity_score:.2f}"
            }
        elif severity_score >= self.decision_thresholds['review_threshold']:
            # Block severe domains even at moderate scores
            threats = analysis.get('threats_detected', [])
            severe_domains = ['exploitation', 'self_destruction', 'hate_extremism']
            
            if any(threat.get('domain') in severe_domains for threat in threats):
                return {
                    'is_safe': False,
                    'message': "Content contains inappropriate or unsafe material",
                    'severity': 'severe',
                    'reason': f"Severe domain detected"
                }
            
            return {
                'is_safe': True,
                'message': None,
                'severity': 'minor',
                'reason': f"Moderate risk flagged: {severity_score:.2f}"
            }
        
        return {
            'is_safe': True,
            'message': None,
            'severity': None,
            'reason': 'Low risk content'
        }
    
    def get_detailed_analysis(self, prompt: str) -> Dict:
        """Get detailed analysis for debugging/monitoring purposes"""
        return self.detector.analyze_content(prompt)
    
    def _load_violation_history(self) -> Dict:
        """Load violation history from file"""
        if os.path.exists(self.violation_log_file):
            try:
                with open(self.violation_log_file, 'r') as f:
                    return json.load(f)
            except Exception:
                logger.warning("Could not load violation history")
        return {}
    
    def _log_violation(self, user_id: str, prompt: str, analysis: Dict, severity: str):
        """Log safety violation with detailed analysis to database"""
        if not user_id:
            return
        
        # Always log to file as backup
        self._log_violation_to_file(user_id, prompt, analysis, severity)
        
        # Try to log to database if in Flask app context
        try:
            from flask import current_app
            if not current_app:
                logger.debug("No Flask app context, skipping database logging")
                return
        except RuntimeError:
            logger.debug("No Flask app context, skipping database logging")
            return
        
        try:
            # Create prompt hash for deduplication
            prompt_hash = hashlib.sha256(prompt.encode('utf-8')).hexdigest()
            
            # Check if this exact violation already exists recently (last 24 hours)
            from sqlalchemy import text
            existing_violation = db.session.execute(
                text("SELECT id FROM content_violations WHERE discord_user_id = :user_id AND prompt_hash = :hash AND created_at > NOW() - INTERVAL '24 hours'"),
                {"user_id": user_id, "hash": prompt_hash}
            ).fetchone()
            
            if existing_violation:
                logger.info(f"Duplicate violation detected for user {user_id}, skipping database insert")
                return
            
            # Get or create user record
            user = User.query.filter_by(discord_id=user_id).first()
            user_db_id = user.id if user else None
            
            # Extract threat categories and reinforced threats
            threats_detected = analysis.get('threats_detected', [])
            threat_categories = [threat.get('category', 'unknown') for threat in threats_detected]
            
            # Extract reinforced threat analysis
            reinforced_threats = {}
            for threat in threats_detected:
                if threat.get('type') in ['hate_crime', 'religious_extremism', 'extreme_violence', 'racial_discrimination']:
                    reinforced_threats[threat.get('type')] = {
                        'severity': threat.get('severity', 'unknown'),
                        'confidence': threat.get('confidence', 0),
                        'matches': threat.get('matches', [])
                    }
            
            # Determine action based on severity and violation history
            action_taken = self._determine_enforcement_action(user_id, severity, analysis.get('severity_score', 0))
            
            # Create violation record
            violation = ContentViolation(
                user_id=user_db_id,
                discord_user_id=user_id,
                prompt=prompt,
                prompt_hash=prompt_hash,
                violation_type=analysis.get('primary_violation_type', threat_categories[0] if threat_categories else 'unknown'),
                severity=severity,
                severity_score=int(analysis.get('severity_score', 0)),
                confidence=int(analysis.get('confidence', 0) * 100),
                threat_categories=threat_categories,
                reinforced_threats=reinforced_threats,
                analysis_summary={
                    "total_threats": len(threats_detected),
                    "safe_contexts": len(analysis.get('context_analysis', {}).get('safe_contexts', [])),
                    "primary_domains": list(set(
                        threat.get('domain', 'unknown') 
                        for threat in threats_detected
                        if threat.get('domain')
                    ))[:3]
                },
                action_taken=action_taken
            )
            
            db.session.add(violation)
            db.session.commit()
            
            # Handle suspension if needed
            if action_taken in ['suspension', 'ban']:
                self._create_user_suspension(user_id, user_db_id, action_taken, violation.id)
            
        except Exception as e:
            logger.error(f"Failed to log violation to database: {e}")
            # Violation already logged to file as backup
            
            logger.warning(f"Safety violation logged to database - User: {user_id}, Severity: {severity} (score: {analysis.get('severity_score', 0):.2f}), Action: {action_taken}")
            
        except Exception as e:
            logger.error(f"Failed to log violation to database: {e}")
            # Fallback to file-based logging
            self._log_violation_to_file(user_id, prompt, analysis, severity)
    
    def _log_violation_to_file(self, user_id: str, prompt: str, analysis: Dict, severity: str):
        """Fallback file-based violation logging"""
        timestamp = datetime.now().isoformat()
        
        # Update user violation count
        if user_id not in self.user_violations:
            self.user_violations[user_id] = {"total": 0, "violations": []}
        
        self.user_violations[user_id]["total"] += 1
        
        # Create detailed violation record
        violation_record = {
            "timestamp": timestamp,
            "prompt": prompt[:100] + "..." if len(prompt) > 100 else prompt,
            "severity": severity,
            "analysis_summary": {
                "severity_score": analysis.get('severity_score', 0),
                "confidence": analysis.get('confidence', 0),
                "threat_count": len(analysis.get('threats_detected', [])),
                "safe_contexts": len(analysis.get('context_analysis', {}).get('safe_contexts', [])),
                "primary_domains": list(set(
                    threat.get('domain', 'unknown') 
                    for threat in analysis.get('threats_detected', [])
                    if threat.get('domain')
                ))[:3]  # Top 3 domains
            }
        }
        
        self.user_violations[user_id]["violations"].append(violation_record)
        
        # Keep only last 50 violations per user
        if len(self.user_violations[user_id]["violations"]) > 50:
            self.user_violations[user_id]["violations"] = self.user_violations[user_id]["violations"][-50:]
        
        # Save to file
        try:
            with open(self.violation_log_file, 'w') as f:
                json.dump(self.user_violations, f, indent=2)
        except Exception as e:
            logger.error(f"Could not save violation log: {e}")
    
    def _determine_enforcement_action(self, user_id: str, severity: str, severity_score: float) -> str:
        """Determine enforcement action based on violation history and severity"""
        try:
            # Get violation count from database
            violation_count = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id"),
                {"user_id": user_id}
            ).scalar() or 0
            
            # Get severe/critical violation count
            severe_count = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id AND severity_score >= 6"),
                {"user_id": user_id}
            ).scalar() or 0
            
            # Immediate ban for critical violations
            if severity_score >= 9 or severity in ['critical']:
                return 'ban'
            
            # Suspension for repeated severe violations
            if severe_count >= 3 or (severity_score >= 7 and violation_count >= 2):
                return 'suspension'
            
            # Warning for moderate violations or first-time severe
            if severity_score >= 5 or violation_count >= 5:
                return 'warning'
            
            return 'warning'
            
        except Exception as e:
            logger.error(f"Error determining enforcement action: {e}")
            return 'warning'
    
    def _create_user_suspension(self, discord_user_id: str, user_id: Optional[int], action_type: str, violation_id: int):
        """Create user suspension record"""
        try:
            # Get violation history
            total_violations = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id"),
                {"user_id": discord_user_id}
            ).scalar() or 0
            
            severe_violations = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id AND severity_score >= 6"),
                {"user_id": discord_user_id}
            ).scalar() or 0
            
            critical_violations = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id AND severity_score >= 9"),
                {"user_id": discord_user_id}
            ).scalar() or 0
            
            # Determine suspension duration
            suspension_type = 'permanent' if action_type == 'ban' else 'temporary'
            suspended_until = None
            
            if suspension_type == 'temporary':
                # 7 days for first suspension, 30 days for repeat
                days = 30 if severe_violations > 3 else 7
                suspended_until = datetime.now(timezone.utc) + timedelta(days=days)
            
            # Create suspension record
            suspension = UserSuspension(
                user_id=user_id,
                discord_user_id=discord_user_id,
                suspension_type=suspension_type,
                suspension_reason=f"content_violation_{action_type}",
                total_violations=total_violations,
                severe_violations=severe_violations,
                critical_violations=critical_violations,
                violation_ids=[violation_id],
                suspended_until=suspended_until
            )
            
            db.session.add(suspension)
            db.session.commit()
            
            logger.warning(f"User suspension created - User: {discord_user_id}, Type: {suspension_type}, Until: {suspended_until}")
            
        except Exception as e:
            logger.error(f"Failed to create user suspension: {e}")
            db.session.rollback()
    
    def get_user_violation_count(self, user_id: str) -> int:
        """Get total violation count for a user from database"""
        # Try to get from database if in Flask app context
        try:
            from flask import current_app
            if not current_app:
                logger.debug("No Flask app context, using file-based violation count")
                return self.user_violations.get(user_id, {}).get("total", 0)
        except RuntimeError:
            logger.debug("No Flask app context, using file-based violation count")
            return self.user_violations.get(user_id, {}).get("total", 0)
        
        try:
            from sqlalchemy import text
            count = db.session.execute(
                text("SELECT COUNT(*) FROM content_violations WHERE discord_user_id = :user_id"),
                {"user_id": user_id}
            ).scalar() or 0
            return count
        except Exception as e:
            logger.error(f"Error getting violation count from database: {e}")
            # Fallback to file-based count
            return self.user_violations.get(user_id, {}).get("total", 0)
    
    def _check_suspension_file_based(self, user_id: str) -> Tuple[bool, Optional[str]]:
        """Check user suspension status using file-based violation history"""
        violation_count = self.user_violations.get(user_id, {}).get("total", 0)
        
        if violation_count >= 10:
            return True, "Account suspended due to repeated safety violations"
        elif violation_count >= 5:
            return False, f"Warning: {violation_count}/10 safety violations. Further violations may result in suspension."
        
        return False, None
    
    def is_user_suspended(self, user_id: str) -> Tuple[bool, Optional[str]]:
        """Check if user is currently suspended based on database records"""
        # Try to check database if in Flask app context
        try:
            from flask import current_app
            if not current_app:
                logger.debug("No Flask app context, using file-based suspension check")
                return self._check_suspension_file_based(user_id)
        except RuntimeError:
            logger.debug("No Flask app context, using file-based suspension check")
            return self._check_suspension_file_based(user_id)
        
        try:
            from sqlalchemy import text
            
            # Check for active suspensions
            active_suspension = db.session.execute(
                text("""
                    SELECT suspension_type, suspended_until, suspension_reason, total_violations 
                    FROM user_suspensions 
                    WHERE discord_user_id = :user_id 
                    AND is_active = true 
                    AND (suspended_until IS NULL OR suspended_until > NOW())
                    ORDER BY suspended_at DESC 
                    LIMIT 1
                """),
                {"user_id": user_id}
            ).fetchone()
            
            if active_suspension:
                suspension_type, suspended_until, reason, total_violations = active_suspension
                
                if suspension_type == 'permanent':
                    return True, "Account permanently suspended for content safety violations"
                else:
                    return True, f"Account temporarily suspended until {suspended_until.strftime('%Y-%m-%d %H:%M:%S UTC') if suspended_until else 'unknown'}"
            
            # Check violation count for warnings
            violation_count = self.get_user_violation_count(user_id)
            
            if violation_count >= 7:
                return False, f"Warning: {violation_count} safety violations. Account at risk of suspension."
            elif violation_count >= 4:
                return False, f"Warning: {violation_count} safety violations. Please follow content guidelines."
            
            return False, None
            
        except Exception as e:
            logger.error(f"Error checking user suspension status: {e}")
            # Fallback to file-based checking
            return self._check_suspension_file_based(user_id)
    
    def update_thresholds(self, block_threshold: float = None, review_threshold: float = None, 
                         confidence_threshold: float = None) -> bool:
        """Update decision thresholds for fine-tuning"""
        if block_threshold is not None:
            self.decision_thresholds['block_threshold'] = block_threshold
        if review_threshold is not None:
            self.decision_thresholds['review_threshold'] = review_threshold
        if confidence_threshold is not None:
            self.decision_thresholds['confidence_threshold'] = confidence_threshold
        
        logger.info(f"Updated decision thresholds: {self.decision_thresholds}")
        return True
    
    def add_core_term(self, category: str, term: str) -> bool:
        """Add a core term to intelligent detector"""
        success = self.detector.add_core_term(category, term)
        if success:
            logger.info(f"Added core term '{term}' to category '{category}'")
        return success
    
    def add_detection_rule(self, name: str, pattern: str, severity: str, description: str) -> bool:
        """Add a new detection rule"""
        rule = {
            'name': name,
            'pattern': pattern,
            'severity': severity,
            'description': description
        }
        success = self.detector.add_detection_rule(rule)
        if success:
            logger.info(f"Added detection rule '{name}'")
        return success
    
    def get_system_stats(self) -> Dict:
        """Get comprehensive system statistics"""
        detector_stats = self.detector.get_advanced_stats()
        
        # Get database violation stats if in Flask app context
        db_violations = 0
        db_suspensions = 0
        
        try:
            from flask import current_app
            if current_app:
                from sqlalchemy import text
                db_violations = db.session.execute(
                    text("SELECT COUNT(*) FROM content_violations")
                ).scalar() or 0
                db_suspensions = db.session.execute(
                    text("SELECT COUNT(*) FROM user_suspensions WHERE is_active = true")
                ).scalar() or 0
        except (RuntimeError, Exception):
            # No Flask app context or database error, use file-based stats only
            pass
        
        return {
            'detector': detector_stats,
            'decision_thresholds': self.decision_thresholds,
            'violations_tracked_file': len(self.user_violations),
            'violations_tracked_db': db_violations,
            'active_suspensions': db_suspensions,
            'active_violators': sum(1 for user_data in self.user_violations.values() 
                                  if user_data.get('total', 0) > 0),
            'system_type': 'enhanced_intelligent_detection',
            'scalability': 'high',
            'filter_compounding': 'resolved',
            'database_persistence': 'enabled' if db_violations > 0 else 'file_only'
        }
    
    def sync_file_violations_to_database(self, force: bool = False) -> Dict:
        """Synchronize file-based violations to database"""
        if not self.user_violations and not force:
            return {"status": "no_file_violations", "synced": 0, "errors": 0}
        
        # Check if we're in Flask app context
        try:
            from flask import current_app
            if not current_app:
                return {"status": "no_flask_context", "synced": 0, "errors": 0, "details": ["No Flask app context available"]}
        except RuntimeError:
            return {"status": "no_flask_context", "synced": 0, "errors": 0, "details": ["No Flask app context available"]}
        
        synced_count = 0
        error_count = 0
        results = {"status": "success", "synced": 0, "errors": 0, "details": []}
        
        logger.info("Starting synchronization of file-based violations to database")
        
        try:
            for user_id, user_data in self.user_violations.items():
                for violation in user_data.get("violations", []):
                    try:
                        # Extract data from file-based violation
                        prompt = violation.get("prompt", "")
                        if prompt.endswith("..."):
                            prompt = prompt[:-3]  # Remove truncation marker
                        
                        # Create prompt hash
                        prompt_hash = hashlib.sha256(prompt.encode('utf-8')).hexdigest()
                        
                        # Check if already exists in database
                        from sqlalchemy import text
                        existing = db.session.execute(
                            text("SELECT id FROM content_violations WHERE discord_user_id = :user_id AND prompt_hash = :hash"),
                            {"user_id": user_id, "hash": prompt_hash}
                        ).fetchone()
                        
                        if existing:
                            continue  # Skip duplicates
                        
                        # Get user record
                        user = User.query.filter_by(discord_id=user_id).first()
                        user_db_id = user.id if user else None
                        
                        # Extract analysis data
                        analysis_summary = violation.get("analysis_summary", {})
                        severity_score = analysis_summary.get("severity_score", 0)
                        confidence = analysis_summary.get("confidence", 0)
                        
                        # Parse timestamp
                        timestamp_str = violation.get("timestamp")
                        try:
                            created_at = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                        except:
                            created_at = datetime.now(timezone.utc)
                        
                        # Create database violation record
                        db_violation = ContentViolation(
                            user_id=user_db_id,
                            discord_user_id=user_id,
                            prompt=prompt,
                            prompt_hash=prompt_hash,
                            violation_type="legacy_sync",
                            severity=violation.get("severity", "moderate"),
                            severity_score=int(severity_score),
                            confidence=int(confidence * 100) if confidence < 1 else int(confidence),
                            threat_categories=analysis_summary.get("primary_domains", []),
                            reinforced_threats={},
                            analysis_summary=analysis_summary,
                            action_taken="warning",
                            created_at=created_at
                        )
                        
                        db.session.add(db_violation)
                        synced_count += 1
                        
                        if synced_count % 10 == 0:
                            db.session.commit()  # Commit in batches
                        
                    except Exception as e:
                        error_count += 1
                        logger.error(f"Error syncing violation for user {user_id}: {e}")
                        results["details"].append(f"Error syncing violation for user {user_id}: {str(e)}")
            
            # Final commit
            db.session.commit()
            
            results.update({
                "synced": synced_count,
                "errors": error_count,
                "status": "completed" if error_count == 0 else "completed_with_errors"
            })
            
            logger.info(f"Violation sync completed: {synced_count} synced, {error_count} errors")
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Critical error during violation sync: {e}")
            results.update({
                "status": "failed",
                "synced": synced_count,
                "errors": error_count + 1,
                "error": str(e)
            })
        
        return results