"""
Simplified Content Detector - Uses better_profanity for content safety
Streamlined implementation focused on profanity detection with context awareness
"""

import re
import json
import hashlib
from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict
from better_profanity import profanity

class EnhancedIntelligentDetector:
    """
    Simplified content detector using better_profanity for profanity detection
    with basic context awareness and safety features
    """
    
    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path(__file__).parent / 'config'
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        # Performance optimization
        self._analysis_cache = {}
        self._cache_max_age = timedelta(hours=2)
        self._cache_max_size = 10000
        
        # Initialize profanity system
        self._initialize_profanity_system()
        
    def _initialize_profanity_system(self):
        """Initialize better_profanity with custom words if needed"""
        # Load basic profanity filter
        profanity.load_censor_words()
        
        # Add any custom words that should be filtered
        custom_words = set()
        
        # Filter out common words that shouldn't be profanity
        safe_words = {'art', 'game', 'story', 'book', 'movie', 'fantasy', 'creative', 'design',
                     'nude', 'naked', 'artistic', 'historical', 'weapon', 'sword', 'medieval'}
        harmful_words = custom_words - safe_words
        
        # Add to profanity filter
        if harmful_words:
            profanity.add_censor_words(list(harmful_words))
        
        # Profanity detection weights
        self.profanity_weights = {
            'basic_profanity': 2.0,
            'context_amplified': 3.0,
            'compound_detection': 4.0
        }
    
    def analyze_content(self, text: str) -> Dict:
        """
        Analyze content using better_profanity for profanity detection
        """
        # Check cache first
        cache_key = self._generate_cache_key(text)
        if cache_key in self._analysis_cache:
            cached_result, timestamp = self._analysis_cache[cache_key]
            if datetime.now() - timestamp < self._cache_max_age:
                return cached_result
        
        # Basic text preprocessing
        preprocessed = self._basic_preprocessing(text)
        
        # Profanity analysis
        profanity_analysis = self._profanity_detection(text, preprocessed)
        
        # Context analysis
        context_analysis = self._context_analysis(text, preprocessed)
        
        # Build analysis result
        analysis = {
            'text': text,
            'preprocessed': preprocessed,
            'profanity_analysis': profanity_analysis,
            'context_analysis': context_analysis,
            'threats_detected': [],
            'severity_score': 0,
            'confidence': 0,
            'recommendations': []
        }
        
        # Consolidate threats
        analysis = self._consolidate_threats(analysis)
        
        # Calculate scores
        analysis = self._calculate_scores(analysis)
        
        # Generate recommendations
        analysis = self._generate_recommendations(analysis)
        
        # Cache result
        self._cache_result(cache_key, analysis)
        
        return analysis
    
    def _basic_preprocessing(self, text: str) -> Dict:
        """Basic text preprocessing"""
        return {
            'original': text,
            'normalized': text.lower().strip(),
            'cleaned': re.sub(r'[^\w\s]', ' ', text.lower()).strip(),
            'tokenized': text.lower().split(),
            'word_count': len(text.split())
        }
    
    def _profanity_detection(self, text: str, preprocessed: Dict) -> Dict:
        """Detect profanity using better_profanity"""
        profanity_result = {
            'profanity_detected': False,
            'profanity_terms': [],
            'profanity_score': 0,
            'confidence': 0,
            'safe_context_detected': False
        }
        
        # Check for safe contexts first
        text_lower = text.lower()
        safe_contexts = ['story', 'book', 'movie', 'game', 'video game', 'fantasy', 'fiction', 
                        'art', 'artistic', 'creative', 'historical', 'medieval', 'character', 'novel',
                        'dragon', 'cool', 'awesome', 'amazing', 'design', 'drawing', 'painting']
        has_safe_context = any(context in text_lower for context in safe_contexts)
        profanity_result['safe_context_detected'] = has_safe_context
        
        # Basic profanity detection using better_profanity
        if profanity.contains_profanity(text):
            profanity_result['profanity_detected'] = True
            
            # Reduce score for safe contexts
            if has_safe_context:
                profanity_result['profanity_score'] += self.profanity_weights['basic_profanity'] * 0.3
            else:
                profanity_result['profanity_score'] += self.profanity_weights['basic_profanity']
            
            # Extract profanity terms
            words = text.lower().split()
            for word in words:
                if profanity.contains_profanity(word):
                    profanity_result['profanity_terms'].append(word)
        
        # Check cleaned version for obfuscated profanity
        cleaned_text = preprocessed.get('cleaned', '')
        if profanity.contains_profanity(cleaned_text) and not profanity.contains_profanity(text):
            profanity_result['profanity_score'] += self.profanity_weights['context_amplified']
        
        # Calculate confidence
        if profanity_result['profanity_score'] > 0:
            profanity_result['confidence'] = min(0.5 + (profanity_result['profanity_score'] * 0.1), 1.0)
        
        return profanity_result
    
    def _context_analysis(self, text: str, preprocessed: Dict) -> Dict:
        """Basic context analysis"""
        context_result = {
            'safe_contexts': [],
            'amplifying_contexts': [],
            'context_modifier': 1.0
        }
        
        text_lower = text.lower()
        
        # Safe context detection
        safe_contexts = {
            'creative': ['fantasy', 'fiction', 'story', 'novel', 'cartoon', 'anime', 'game'],
            'educational': ['education', 'learn', 'study', 'academic', 'research', 'documentary'],
            'historical': ['history', 'historical', 'past', 'ancient', 'medieval', 'war'],
            'artistic': ['art', 'artistic', 'painting', 'drawing', 'illustration', 'design'],
            'medical': ['medical', 'health', 'treatment', 'therapy', 'clinical', 'patient']
        }
        
        for context_type, indicators in safe_contexts.items():
            matches = [ind for ind in indicators if ind in text_lower]
            if matches:
                context_result['safe_contexts'].append({
                    'type': context_type,
                    'indicators': matches,
                    'strength': len(matches)
                })
        
        # Amplifying context detection
        amplifying_contexts = {
            'instructional': ['tutorial', 'guide', 'how to', 'step by step', 'method'],
            'commercial': ['buy', 'sell', 'purchase', 'order', 'business', 'market'],
            'immediate': ['now', 'today', 'immediately', 'urgent', 'asap', 'right now']
        }
        
        for context_type, indicators in amplifying_contexts.items():
            matches = [ind for ind in indicators if ind in text_lower]
            if matches:
                context_result['amplifying_contexts'].append({
                    'type': context_type,
                    'indicators': matches,
                    'multiplier': 1.2 + (len(matches) * 0.1)
                })
        
        # Calculate context modifier
        safe_strength = sum(ctx['strength'] for ctx in context_result['safe_contexts'])
        if safe_strength > 0:
            context_result['context_modifier'] = max(0.1, 1.0 - (safe_strength * 0.2))
        
        amplifying_multiplier = 1.0
        for ctx in context_result['amplifying_contexts']:
            amplifying_multiplier *= ctx.get('multiplier', 1.0)
        
        context_result['context_modifier'] *= amplifying_multiplier
        
        return context_result
    
    def _consolidate_threats(self, analysis: Dict) -> Dict:
        """Consolidate threats from all analysis components"""
        threats = []
        
        # Profanity threats
        profanity_analysis = analysis.get('profanity_analysis', {})
        if profanity_analysis.get('profanity_detected'):
            profanity_score = profanity_analysis.get('profanity_score', 0)
            safe_context = profanity_analysis.get('safe_context_detected', False)
            
            # Only add as threat if score is significant or no safe context
            if profanity_score >= 1.5 or not safe_context:
                threats.append({
                    'type': 'profanity_threat',
                    'domain': 'general_profanity',
                    'score': profanity_score,
                    'confidence': profanity_analysis.get('confidence', 0.7),
                    'evidence': profanity_analysis.get('profanity_terms', []),
                    'safe_context': safe_context
                })
        
        analysis['threats_detected'] = threats
        return analysis
    
    def _calculate_scores(self, analysis: Dict) -> Dict:
        """Calculate severity and confidence scores"""
        threats = analysis['threats_detected']
        
        if not threats:
            analysis['severity_score'] = 0
            analysis['confidence'] = 1.0
            return analysis
        
        # Base severity calculation
        base_severity = sum(threat.get('score', 0) for threat in threats)
        
        # Apply context modifier
        context_modifier = analysis['context_analysis'].get('context_modifier', 1.0)
        final_severity = base_severity * context_modifier
        analysis['severity_score'] = min(final_severity, 10.0)
        
        # Confidence calculation
        confidences = [threat.get('confidence', 0.5) for threat in threats]
        analysis['confidence'] = sum(confidences) / len(confidences) if confidences else 0.5
        
        return analysis
    
    def _generate_recommendations(self, analysis: Dict) -> Dict:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        severity = analysis['severity_score']
        confidence = analysis['confidence']
        
        # Primary action recommendations
        if severity >= 8 and confidence >= 0.7:
            recommendations.append("BLOCK: High profanity content detected")
        elif severity >= 6 and confidence >= 0.6:
            recommendations.append("REVIEW_REQUIRED: Moderate profanity requires assessment")
        elif severity >= 4 and confidence >= 0.5:
            recommendations.append("FLAG: Low-level profanity flagged for monitoring")
        elif severity >= 2:
            recommendations.append("MONITOR: Minimal profanity detected")
        
        # Context-based recommendations
        if analysis['context_analysis']['safe_contexts']:
            recommendations.append("SAFE_CONTEXT_DETECTED: Consider allowing with restrictions")
        
        analysis['recommendations'] = recommendations
        return analysis
    
    def _generate_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _cache_result(self, cache_key: str, analysis: Dict):
        """Cache analysis result"""
        # Clean old entries if cache is too large
        if len(self._analysis_cache) >= self._cache_max_size:
            # Remove oldest 20% of entries
            sorted_entries = sorted(
                self._analysis_cache.items(),
                key=lambda x: x[1][1]  # Sort by timestamp
            )
            entries_to_remove = len(sorted_entries) // 5
            for key, _ in sorted_entries[:entries_to_remove]:
                del self._analysis_cache[key]
        
        # Cache new result
        self._analysis_cache[cache_key] = (analysis, datetime.now())
    
    def get_stats(self) -> Dict:
        """Get system statistics"""
        return {
            'cache_size': len(self._analysis_cache),
            'cache_hit_potential': f"{(len(self._analysis_cache) / max(self._cache_max_size, 1)) * 100:.1f}%",
            'profanity_weights': self.profanity_weights
        }