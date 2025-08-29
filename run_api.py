#!/usr/bin/env python3
"""
Startup script for AI Image Generator API
"""

import os
import sys
import logging
from api import app, initialize_services, config

def main():
    """Main entry point for the API server"""
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, config.log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('api.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = logging.getLogger(__name__)
    
    # Validate configuration
    try:
        config.validate()
        logger.info("Configuration validated successfully")
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    # Initialize services
    try:
        initialize_services()
        logger.info("Services initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        sys.exit(1)
    
    # Start the API server
    logger.info(f"Starting AI Image Generator API on {config.api_host}:{config.api_port}")
    logger.info("API Documentation:")
    logger.info("  GET  /api/health - Health check")
    logger.info("  GET  /api/credits - Get user credits")
    logger.info("  POST /api/daily-bonus - Claim daily bonus")
    logger.info("  POST /api/generate/image - Generate image from prompt")
    logger.info("  POST /api/generate/sticker - Generate sticker from prompt")
    logger.info("  POST /api/edit/image - Edit uploaded image")
    
    try:
        app.run(
            debug=False,
            host=config.api_host,
            port=config.api_port
        )
    except KeyboardInterrupt:
        logger.info("API server shutdown requested")
    except Exception as e:
        logger.error(f"Failed to start API server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()