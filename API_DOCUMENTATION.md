# AI Image Generator API Documentation

This API provides access to AI image generation, sticker creation, and image editing services.

## Overview

The API is a REST API with all core functionality:
- Image generation with multiple aspect ratios
- Sticker creation with transparent backgrounds  
- Image editing using AI
- Credit system with subscription tiers
- Content safety validation
- WooCommerce integration (optional)

## Authentication

All API endpoints require an API key passed in the `X-API-Key` header:

```bash
curl -H "X-API-Key: your-api-key-here" https://api.example.com/api/health
```

### Required Headers

- `X-API-Key`: Your API key (required)
- `X-User-ID`: Unique user identifier (optional, defaults to API key)
- `X-User-Name`: Display name for the user (optional, defaults to user ID)
- `X-User-Tier`: Subscription tier - `free`, `supporter`, `supporter_plus`, `super_supporter` (optional, defaults to `free`)

## Environment Variables

Create a `.env` file with the following variables:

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

# Image Generation Settings
IMAGE_ASPECT_RATIO=16:9
IMAGE_QUALITY=high
IMAGE_OUTPUT_FORMAT=webp
LOG_LEVEL=INFO
```

## API Endpoints

### Health Check

**GET** `/api/health`

Check if the API is running.

**Response:**
```json
{
    "status": "healthy",
    "service": "AI Image Generator API", 
    "version": "1.0.0"
}
```

### Get Credits

**GET** `/api/credits`

Get user's current credit information and subscription details.

**Headers:**
- `X-API-Key`: Your API key
- `X-User-ID`: User identifier
- `X-User-Tier`: User's subscription tier

**Response:**
```json
{
    "tier": {
        "tier_name": "Free Creator",
        "monthly_credits": 10,
        "generation_cost": 1,
        "monthly_cost": "Free"
    },
    "monthly_allowance": 10,
    "used_this_month": 3,
    "remaining": 7,
    "reset_date": "2024-01-01T00:00:00Z",
    "next_reset": "2024-02-01T00:00:00Z",
    "has_credits": true
}
```

### Claim Daily Bonus

**POST** `/api/daily-bonus`

Claim daily login bonus credits (if eligible).

**Response:**
```json
{
    "success": true,
    "message": "Daily login bonus - Earned 1 credits! Current streak: 5 days"
}
```

### Generate Image

**POST** `/api/generate/image`

Generate an image from a text prompt.

**Headers:**
- `X-API-Key`: Your API key
- `X-User-ID`: User identifier  
- `X-User-Tier`: User's subscription tier
- `Content-Type`: `application/json`

**Body:**
```json
{
    "prompt": "A beautiful sunset over mountains",
    "aspect_ratio": "16:9",
    "format": "base64"
}
```

**Parameters:**
- `prompt` (required): Text description of the image to generate
- `aspect_ratio` (optional): `1:1`, `16:9`, `9:16`, or `4:3` (default: `1:1`)
- `format` (optional): `base64` or `file` (default: `base64`)

**Response (base64 format):**
```json
{
    "success": true,
    "image": "iVBORw0KGgoAAAANSUhEUgAA...",
    "metadata": {
        "generation_time": 12.5,
        "aspect_ratio": "16:9"
    },
    "session_key": "session-uuid"
}
```

**Response (file format):**
Returns image file directly with `Content-Type: image/png`

### Generate Sticker

**POST** `/api/generate/sticker`

Generate a sticker with transparent background.

**Body:**
```json
{
    "prompt": "A cute cat with big eyes",
    "format": "base64"
}
```

**Response:**
```json
{
    "success": true,
    "sticker": "UklGRjIAAABXRUJQVlA4...",
    "format": "webp"
}
```

### Edit Image

**POST** `/api/edit/image`

Edit an uploaded image using AI.

**Headers:**
- `X-API-Key`: Your API key
- `Content-Type`: `multipart/form-data`

**Form Data:**
- `image`: Image file to edit (required)
- `prompt`: Edit instruction (required)
- `format`: Response format - `base64` or `file` (optional)

**Response:**
```json
{
    "success": true,
    "image": "iVBORw0KGgoAAAANSUhEUgAA...",
    "metadata": {
        "generation_time": 8.3,
        "edit_type": "modification"
    }
}
```

## Error Responses

All endpoints return appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid parameters)
- `401` - Unauthorized (missing/invalid API key)
- `402` - Payment Required (insufficient credits)
- `403` - Forbidden (account suspended)
- `429` - Too Many Requests (concurrent request limit)
- `500` - Internal Server Error

**Error Response Format:**
```json
{
    "error": "Detailed error message"
}
```

## Credit System

### Subscription Tiers

- **Free Creator**: 10 monthly credits + 15 stickers
- **Supporter**: 57 monthly credits + unlimited stickers ($4/month)  
- **Supporter+**: 71 monthly credits + premium features ($5/month)
- **Super Supporter**: 143 monthly credits + VIP status ($10/month)

### Credit Costs

- Image generation: 1 credit
- Sticker creation: 1 credit (or free tier allowance)
- Image editing: 1 credit

### Bonus Credits

- Daily login bonus: 1-3 credits based on streak
- First creation bonus: 3 credits
- Achievement rewards: Various amounts

## Content Safety

All prompts are automatically validated for safety:
- Harmful content detection
- Inappropriate content filtering  
- User suspension for severe violations
- Multi-language support

## Rate Limiting

- Maximum 1 concurrent request per user
- Requests are queued and processed in order
- Typical processing time: 5-30 seconds

## Installation & Setup

1. **Install Dependencies:**
```bash
pip install -r requirements_api.txt
```

2. **Set Environment Variables:**
Copy `.env.example` to `.env` and fill in your values.

3. **Initialize Database:**
```bash
python -c "from main import app, db; app.app_context().push(); db.create_all()"
```

4. **Start API Server:**
```bash
python run_api.py
```

The API will be available at `http://localhost:8000`

## Example Usage

### Python Example
```python
import requests
import base64

# Set up headers
headers = {
    'X-API-Key': 'your-api-key',
    'X-User-ID': 'user123',
    'X-User-Name': 'John Doe',
    'X-User-Tier': 'free',
    'Content-Type': 'application/json'
}

# Generate an image
response = requests.post(
    'http://localhost:8000/api/generate/image',
    headers=headers,
    json={
        'prompt': 'A futuristic city at sunset',
        'aspect_ratio': '16:9',
        'format': 'base64'
    }
)

if response.status_code == 200:
    data = response.json()
    # Decode base64 image
    image_data = base64.b64decode(data['image'])
    with open('generated_image.png', 'wb') as f:
        f.write(image_data)
    print("Image generated successfully!")
else:
    print(f"Error: {response.json()['error']}")
```

### cURL Example
```bash
# Check health
curl -X GET \
  -H "X-API-Key: your-api-key" \
  http://localhost:8000/api/health

# Generate image  
curl -X POST \
  -H "X-API-Key: your-api-key" \
  -H "X-User-ID: user123" \
  -H "Content-Type: application/json" \
  -d '{"prompt": "A beautiful landscape", "aspect_ratio": "16:9"}' \
  http://localhost:8000/api/generate/image

# Edit image
curl -X POST \
  -H "X-API-Key: your-api-key" \
  -F "image=@input.jpg" \
  -F "prompt=Add a rainbow to the sky" \
  http://localhost:8000/api/edit/image
```

## API Features

The API provides comprehensive functionality:
- `/image` → `POST /api/generate/image`
- `/image-wide` → `POST /api/generate/image` (aspect_ratio: "16:9")  
- `/image-square` → `POST /api/generate/image` (aspect_ratio: "1:1")
- `/image-tall` → `POST /api/generate/image` (aspect_ratio: "9:16")
- `/sticker` → `POST /api/generate/sticker`
- `/edit` → `POST /api/edit/image`
- `/credits` → `GET /api/credits`
- `/daily-bonus` → `POST /api/daily-bonus`

All business logic, credit system, and safety features have been preserved.