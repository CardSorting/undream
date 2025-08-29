"""
API Configuration class
"""

import os
from dotenv import load_dotenv

load_dotenv()

class APIConfig:
    """Configuration class for the API-only version"""
    
    def __init__(self):        
        # Replicate configuration (for image generation)
        self.replicate_api_token = os.getenv("REPLICATE_API_TOKEN")
        
        # Runware configuration for flux kontext image editing
        self.runware_api_key = os.getenv("RUNWARE_API_KEY")
        
        # FAL AI configuration for FLUX.1 Kontext image editing
        self.fal_api_key = os.getenv("FAL_KEY")
        
        # WooCommerce configuration
        self.woocommerce_store_url = os.getenv("WOOCOMMERCE_STORE_URL")
        self.woocommerce_consumer_key = os.getenv("WOOCOMMERCE_CONSUMER_KEY")
        self.woocommerce_consumer_secret = os.getenv("WOOCOMMERCE_CONSUMER_SECRET")
        
        # WordPress media upload credentials
        self.wp_username = os.getenv("WP_USERNAME")
        self.wp_password = os.getenv("WP_APP_PASSWORD")
        
        # Enable WooCommerce if all credentials are available
        self.woocommerce_enabled = bool(self.woocommerce_store_url and 
                                      self.woocommerce_consumer_key and 
                                      self.woocommerce_consumer_secret)
        
        # Image generation configuration
        self.qwen_model = os.getenv("QWEN_MODEL", "qwen/qwen-image")
        self.image_aspect_ratio = os.getenv("IMAGE_ASPECT_RATIO", "16:9")
        self.image_quality = os.getenv("IMAGE_QUALITY", "high")
        self.image_output_format = os.getenv("IMAGE_OUTPUT_FORMAT", "webp")
        
        # API configuration
        self.api_key = os.getenv("API_KEY", "your-api-key-here")
        self.api_host = os.getenv("API_HOST", "0.0.0.0")
        self.api_port = int(os.getenv("API_PORT", 8000))
        
        # Database configuration
        database_url = os.getenv("DATABASE_URL")
        if database_url and database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        self.database_url = database_url
        
        # Logging configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        
    def validate(self):
        """Validate that all required configuration is present"""
        errors = []
        
        if not self.replicate_api_token:
            errors.append("REPLICATE_API_TOKEN is required")
            
        if not self.database_url:
            errors.append("DATABASE_URL is required")
            
        # WooCommerce validation - only if enabled
        if self.woocommerce_enabled:
            if not self.woocommerce_store_url:
                errors.append("WOOCOMMERCE_STORE_URL is required when WooCommerce is enabled")
            if not self.woocommerce_consumer_key:
                errors.append("WOOCOMMERCE_CONSUMER_KEY is required when WooCommerce is enabled")
            if not self.woocommerce_consumer_secret:
                errors.append("WOOCOMMERCE_CONSUMER_SECRET is required when WooCommerce is enabled")
        
        if errors:
            raise ValueError(f"Configuration errors: {', '.join(errors)}")
        
        return True