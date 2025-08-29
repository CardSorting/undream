"""
SEO JSON Parser - Single Responsibility: JSON response parsing and validation
Handles malformed JSON responses from AI services with robust error recovery
"""
import json
import logging
import re
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class SEOJSONParser:
    """
    Handles JSON parsing for SEO responses with error recovery
    Single Responsibility: JSON parsing and validation only
    """
    
    def __init__(self):
        """Initialize JSON parser with recovery strategies"""
        self.recovery_patterns = [
            self._fix_unescaped_quotes,
            self._fix_trailing_commas,
            self._fix_malformed_strings,
            self._extract_json_block
        ]
    
    def parse_seo_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Parse SEO response with robust error handling
        
        Args:
            response_text: Raw response text from AI service
            
        Returns:
            Parsed JSON dictionary or None if parsing fails
        """
        if not response_text or not response_text.strip():
            logger.warning("Empty response text provided")
            return None
        
        # Try direct parsing first
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            logger.info(f"Direct JSON parsing failed: {e}")
            return self._attempt_recovery(response_text)
    
    def _attempt_recovery(self, response_text: str) -> Optional[Dict[str, Any]]:
        """Attempt to recover malformed JSON using various strategies"""
        
        for i, recovery_func in enumerate(self.recovery_patterns):
            try:
                logger.info(f"Attempting recovery strategy {i+1}: {recovery_func.__name__}")
                fixed_text = recovery_func(response_text)
                
                if fixed_text != response_text:  # Only try parsing if text changed
                    result = json.loads(fixed_text)
                    logger.info(f"Successfully recovered JSON using strategy {i+1}")
                    return result
                    
            except json.JSONDecodeError:
                continue
            except Exception as e:
                logger.warning(f"Recovery strategy {i+1} failed: {e}")
                continue
        
        logger.error("All JSON recovery strategies failed")
        return None
    
    def _fix_unescaped_quotes(self, text: str) -> str:
        """Fix unescaped quotes in JSON strings"""
        try:
            # Pattern to find string values with unescaped quotes
            pattern = r'"([^"]*)":\s*"([^"]*(?:[^\\]")[^"]*)"'
            
            def fix_quotes(match):
                key = match.group(1)
                value = match.group(2)
                # Escape internal quotes
                fixed_value = value.replace('"', '\\"')
                return f'"{key}": "{fixed_value}"'
            
            return re.sub(pattern, fix_quotes, text)
        except Exception:
            return text
    
    def _fix_trailing_commas(self, text: str) -> str:
        """Remove trailing commas before closing braces/brackets"""
        try:
            # Remove trailing commas before } or ]
            text = re.sub(r',\s*([}\]])', r'\1', text)
            return text
        except Exception:
            return text
    
    def _fix_malformed_strings(self, text: str) -> str:
        """Fix common string malformation issues"""
        try:
            # Fix newlines in strings
            text = re.sub(r'"\s*\n\s*"', '""', text)
            
            # Fix unclosed strings at end of fields
            text = re.sub(r':\s*"([^"]*)\n\s*[,}]', r': "\1",', text)
            
            return text
        except Exception:
            return text
    
    def _extract_json_block(self, text: str) -> str:
        """Extract JSON block from response that may contain extra text"""
        try:
            # Look for JSON block between { and }
            start = text.find('{')
            if start == -1:
                return text
            
            # Find matching closing brace
            brace_count = 0
            end = start
            
            for i in range(start, len(text)):
                if text[i] == '{':
                    brace_count += 1
                elif text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end = i + 1
                        break
            
            extracted = text[start:end]
            logger.info(f"Extracted JSON block: {len(extracted)} characters")
            return extracted
            
        except Exception:
            return text
    
    def validate_seo_structure(self, parsed_json: Dict[str, Any]) -> bool:
        """
        Validate that parsed JSON has expected SEO structure
        
        Args:
            parsed_json: Parsed JSON dictionary
            
        Returns:
            True if structure is valid, False otherwise
        """
        required_fields = ['title', 'short_description']
        optional_fields = ['long_description', 'meta_keywords', 'product_tags', 'alt_text', 'seo_slug']
        
        try:
            # Check required fields
            for field in required_fields:
                if field not in parsed_json:
                    logger.warning(f"Missing required field: {field}")
                    return False
                if not isinstance(parsed_json[field], str) or not parsed_json[field].strip():
                    logger.warning(f"Invalid or empty required field: {field}")
                    return False
            
            # Validate optional fields if present
            for field in optional_fields:
                if field in parsed_json:
                    value = parsed_json[field]
                    if field in ['meta_keywords'] and not isinstance(value, list):
                        logger.warning(f"Field {field} should be a list")
                        return False
                    elif field in ['product_tags'] and not isinstance(value, list):
                        logger.warning(f"Field {field} should be a list")
                        return False
                    elif field in ['title', 'short_description', 'long_description', 'alt_text', 'seo_slug']:
                        if not isinstance(value, str):
                            logger.warning(f"Field {field} should be a string")
                            return False
            
            logger.info("SEO JSON structure validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating SEO structure: {e}")
            return False
    
    def sanitize_seo_content(self, parsed_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sanitize SEO content for safe use
        
        Args:
            parsed_json: Parsed JSON dictionary
            
        Returns:
            Sanitized JSON dictionary
        """
        try:
            sanitized = parsed_json.copy()
            
            # Sanitize string fields
            string_fields = ['title', 'short_description', 'long_description', 'alt_text', 'seo_slug']
            for field in string_fields:
                if field in sanitized and isinstance(sanitized[field], str):
                    # Remove excessive whitespace
                    sanitized[field] = ' '.join(sanitized[field].split())
                    # Limit length for safety
                    if field == 'title':
                        sanitized[field] = sanitized[field][:100]
                    elif field == 'short_description':
                        sanitized[field] = sanitized[field][:200]
                    elif field == 'alt_text':
                        sanitized[field] = sanitized[field][:150]
                    elif field == 'seo_slug':
                        # Create safe URL slug
                        sanitized[field] = re.sub(r'[^a-z0-9-]', '', sanitized[field].lower().replace(' ', '-'))[:50]
            
            # Sanitize list fields
            if 'meta_keywords' in sanitized and isinstance(sanitized['meta_keywords'], list):
                sanitized['meta_keywords'] = [str(k).strip() for k in sanitized['meta_keywords'][:15] if str(k).strip()]
            
            if 'product_tags' in sanitized and isinstance(sanitized['product_tags'], list):
                # Ensure tags have proper structure
                tags = []
                for tag in sanitized['product_tags'][:10]:
                    if isinstance(tag, dict) and 'name' in tag:
                        tags.append(tag)
                    elif isinstance(tag, str):
                        tags.append({'name': tag.strip()})
                sanitized['product_tags'] = tags
            
            logger.info("SEO content sanitization completed")
            return sanitized
            
        except Exception as e:
            logger.error(f"Error sanitizing SEO content: {e}")
            return parsed_json