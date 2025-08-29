# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Database Setup
```bash
# Initialize database tables
python -c "from main import app, db; app.app_context().push(); db.create_all()"
```

### Running the Application
```bash
# Development server
python api.py

# Production server
python run_api.py

# Flask app initialization only
python main.py
```

### Testing and Validation
```bash
# Test API health
curl -H "X-API-Key: your-api-key" http://localhost:8000/api/health

# Check dependencies
pip install -r requirements.txt
```

## Architecture Overview

This is an **AI Image Generation API** converted from a bot to a REST API, maintaining complete feature parity. The system uses a **service-oriented architecture** with clear separation of concerns.

### Core Application Structure

- **`main.py`** - Flask app initialization and database setup
- **`api.py`** - Complete REST API implementation with all endpoints
- **`api_config.py`** - Configuration management
- **`models.py`** - SQLAlchemy database models for users, sessions, images, mockups
- **`run_api.py`** - Production startup script

### Service Layer Architecture

The application follows a **unified service pattern** where each major feature has its own service:

#### Primary Services (in `services/`)
- **`image_orchestration_service.py`** - Orchestrates all image generation workflows
- **`queue_manager.py`** - Unified job queue system replacing all previous queues
- **`unified_job_queue.py`** - Core queue processing infrastructure
- **`job_processors.py`** - Individual job type processors
- **`api_credit_service.py`** - Credit management system with subscription tiers
- **`content_safety_service.py`** - Content moderation and user suspension
- **`woocommerce_service_v2.py`** - WooCommerce product creation and sync

#### Specialized Services
- **`services/mockup/`** - Product mockup generation system with extensible factories
- **`services/woocommerce/`** - WooCommerce integration services (product factories, image upload, etc.)
- **`services/seo/`** - SEO optimization for generated content
- **`services/content_safety/`** - Enhanced content safety detection system

### Database Models

The system uses **PostgreSQL** with the following key models:
- **User** - User accounts, credits, subscription tiers, achievements
- **Session** - Persistent user sessions for multi-turn interactions  
- **Image** - Generated images with metadata and WooCommerce sync status
- **ProductMockup** - Product variations with mockup data
- **ContentViolation** - Content safety tracking and enforcement
- **UserSuspension** - User suspension management

### Queue System

The application uses a **unified job queue** (`UnifiedJobQueue`) that consolidates all previous queue systems:
- Async job processing with priorities and dependencies
- Job types: IMAGE, STICKER, MOCKUP, SEO, WOOCOMMERCE, EDITING
- Automatic retry logic and error handling
- Background processing for long-running tasks

### External Integrations

- **Image Generation**: Replicate API, FAL.ai for FLUX models
- **WooCommerce**: Product creation, image upload, inventory sync
- **WordPress**: Media upload service for WooCommerce stores
- **Content Safety**: Multi-tier violation detection and user management

## Development Patterns

### Service Initialization
Services are initialized in `api.py` with dependency injection pattern. The queue manager coordinates all async operations.

### Credit System
Uses atomic transactions for credit deduction/refund. Supports subscription tiers (free, supporter, supporter_plus, super_supporter) with different credit allocations.

### Error Handling
All API endpoints use consistent error handling with credit refunds on failures and proper HTTP status codes.

### Content Safety
Multi-level content validation with automatic user suspension based on violation severity and frequency.

### Database Operations
Uses Flask-SQLAlchemy with proper session management and timezone-aware datetime handling.

## Configuration

Environment variables are managed through `api_config.py` and loaded from `.env`. See `env.example` for required variables including API keys for Replicate, FAL.ai, and optional WooCommerce credentials.