# AI Image Generator API

A complete REST API for AI-powered image generation, editing, and product mockup creation with WooCommerce integration.

## 🚀 Features

- **Image Generation**: Create images from text prompts with multiple aspect ratios
- **Sticker Creation**: Generate stickers with transparent backgrounds
- **Image Editing**: Edit uploaded images using AI
- **Product Mockups**: Generate realistic product visualizations (13+ product types)
- **Complete Product Workflow**: Image → Mockup → WooCommerce sync in one call
- **Credit System**: Subscription tiers, daily bonuses, and achievements
- **Content Safety**: Automatic prompt validation and user suspension
- **WooCommerce Integration**: Automatic product creation and sync

## 📁 Project Structure

```
├── api.py                          # Main API application
├── api_config.py                   # API configuration
├── main.py                         # Flask app and database initialization
├── run_api.py                      # Production startup script
├── models.py                       # Database models
├── requirements.txt                # Python dependencies
├── env.example                     # Environment configuration template
├── services/                       # Core business logic services
│   ├── api_credit_service.py      # Credit management (API version)
│   ├── content_safety_service.py  # Content moderation
│   ├── image_generation_service.py # Image generation
│   ├── image_editing_service.py   # Image editing
│   ├── queue_manager.py           # Job queue management
│   ├── woocommerce_service_v2.py  # WooCommerce integration
│   ├── mockup/                    # Product mockup generators
│   └── woocommerce/               # WooCommerce product factories
├── utils/                         # Utility functions
└── docs/
    ├── API_DOCUMENTATION.md       # Basic API documentation
    ├── API_MOCKUP_DOCUMENTATION.md # Complete API with mockup features
    └── MOCKUP_API_EXPLANATION.md  # Technical mockup system explanation
```

## ⚡ Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd ai-image-generator-api

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp env.example .env

# Edit .env with your API keys and configuration
```

### 3. Database Setup

```bash
# Initialize database
python -c "from main import app, db; app.app_context().push(); db.create_all()"
```

### 4. Database Migration (If Upgrading)

If you're upgrading from an older version with custom session management:

```bash
# Run the authentication migration script
python migrate_auth.py

# This will:
# - Add new authentication columns to the database
# - Migrate existing users to the new system
# - Create a default admin user (admin@example.com / admin123)
```

### 5. Start the API

```bash
# Development server
python api.py

# Production server
python run_api.py
```

The API will be available at `http://localhost:8000`

### 6. Test the Authentication System

```bash
# Run the test script to verify everything works
python test_auth.py
```

## 🔑 Authentication

The API supports two authentication methods:

### 1. Flask-Login (Recommended)
Register and login with email/password for full user account features:

```bash
# Register a new user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### 2. API Key (Backward Compatibility)
Use API key authentication for existing integrations:

```bash
curl -H "X-API-Key: your-api-key-here" http://localhost:8000/api/health
```

### Optional Headers (API Key Mode)

- `X-User-ID`: Unique user identifier
- `X-User-Name`: Display name for the user
- `X-User-Tier`: Subscription tier (`free`, `supporter`, `supporter_plus`, `super_supporter`)

### User Management Endpoints

- `GET /auth/profile` - Get user profile
- `PUT /auth/profile` - Update profile
- `POST /auth/change-password` - Change password
- `POST /auth/logout` - Logout

## 🎯 Key API Endpoints

### Health Check
```bash
GET /api/health
```

### Generate Image
```bash
POST /api/generate/image
Content-Type: application/json

{
    "prompt": "A beautiful sunset over mountains",
    "aspect_ratio": "16:9"
}
```

### Generate Product Mockup
```bash
POST /api/generate/mockup
Content-Type: multipart/form-data

image: <image_file>
product_type: shirt
original_prompt: Beautiful sunset design
```

### Complete Product Workflow
```bash
POST /api/generate/complete-product
Content-Type: application/json

{
    "prompt": "Cool dragon design",
    "product_type": "hoodie"
}
```

## 🛍️ Available Product Types

- `shirt` - T-shirt mockups
- `hoodie` - Hoodie mockups
- `mug` - Coffee mug mockups
- `phone_case` - Phone case mockups
- `notebook` - Notebook covers
- `pinback_button` - Buttons/pins
- `magnet` - Refrigerator magnets
- `tote_bag` - Tote bags
- `poster` - Posters
- `sticker` - Stickers
- `coasters` - Drink coasters
- `playmat` - Gaming playmats
- `instant_film` - Instant photos

## 💰 Credit System

### Costs
- **Image Generation**: 1 credit
- **Sticker Creation**: 1 credit (free tier allowance available)
- **Product Mockup**: 1 credit
- **Complete Product**: 2 credits

### Subscription Tiers
- **Free Creator**: 10 monthly credits + 15 stickers
- **Supporter**: 57 monthly credits ($4/month)
- **Supporter+**: 71 monthly credits ($5/month)
- **Super Supporter**: 143 monthly credits ($10/month)

## 🔧 Environment Variables

```env
# API Configuration
API_KEY=your-secure-api-key-here
API_HOST=0.0.0.0
API_PORT=8000

# Database
DATABASE_URL=postgresql://username:password@localhost/dbname

# AI Services
REPLICATE_API_TOKEN=your-replicate-token
FAL_KEY=your-fal-ai-key

# WooCommerce (Optional)
WOOCOMMERCE_STORE_URL=https://your-store.com
WOOCOMMERCE_CONSUMER_KEY=your-key
WOOCOMMERCE_CONSUMER_SECRET=your-secret
WP_USERNAME=your-wp-username
WP_APP_PASSWORD=your-wp-app-password
```

## 📚 Documentation

- **[API Documentation](API_DOCUMENTATION.md)** - Basic API usage
- **[Complete API with Mockups](API_MOCKUP_DOCUMENTATION.md)** - Full feature documentation
- **[Mockup System Explanation](MOCKUP_API_EXPLANATION.md)** - Technical details

## 🔄 Migration from Bot

This API was converted from a bot while maintaining 100% feature parity:

| Discord Feature | API Equivalent |
|----------------|----------------|
| `/image` command | `POST /api/generate/image` |
| Button clicks for mockups | `POST /api/generate/mockup` |
| `/credits` command | `GET /api/credits` |
| `/edit` command | `POST /api/edit/image` |
| `/sticker` command | `POST /api/generate/sticker` |

## 🛡️ Security Features

- API key authentication
- Content safety validation
- User suspension handling
- Rate limiting per user
- Atomic credit transactions

## 📊 Monitoring

- Health check endpoint: `/api/health`
- Job status checking: `/api/job/status/<job_id>`
- Credit information: `/api/credits`

## 🤝 Contributing

This is a production API converted from a bot. The codebase maintains enterprise-level architecture with:

- SOLID principles
- Service-oriented architecture
- Comprehensive error handling
- Atomic transactions
- Queue-based processing

## 📄 License

[Your license information here]

## 🆘 Support

For API support and documentation, refer to the included documentation files or contact the development team.