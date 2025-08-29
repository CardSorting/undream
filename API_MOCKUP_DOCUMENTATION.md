# AI Image Generator API with Mockup Support

## 🚀 Complete Feature Set

This enhanced API includes **full bot feature parity** with product mockup generation:

- ✅ **Image Generation** - Create images from text prompts
- ✅ **Sticker Creation** - Generate stickers with transparent backgrounds
- ✅ **Image Editing** - Edit uploaded images with AI
- ✅ **Product Mockups** - Generate realistic product visualizations
- ✅ **Complete Product Workflow** - Image → Mockup → WooCommerce in one call
- ✅ **Credit System** - Subscription tiers and bonus credits
- ✅ **Content Safety** - Automatic prompt validation
- ✅ **WooCommerce Integration** - Automatic product creation

## 🆕 New Mockup Endpoints

### Get Available Product Types

**GET** `/api/product-types`

Get list of available product types for mockup generation.

```bash
curl -H "X-API-Key: your-key" http://localhost:8000/api/product-types
```

**Response:**
```json
{
    "product_types": ["shirt", "hoodie", "mug", "phone_case", "notebook", "pinback_button", "magnet", "tote_bag", "poster", "sticker", "coasters", "playmat", "instant_film"],
    "descriptions": {
        "shirt": "T-shirt mockups",
        "hoodie": "Hoodie mockups", 
        "mug": "Coffee mug mockups",
        "phone_case": "Phone case mockups",
        "notebook": "Notebook cover mockups",
        "pinback_button": "Button/pin mockups",
        "magnet": "Refrigerator magnet mockups",
        "tote_bag": "Tote bag mockups",
        "poster": "Poster mockups",
        "sticker": "Sticker mockups",
        "coasters": "Drink coaster sets",
        "playmat": "Gaming playmat mockups",
        "instant_film": "Instant photo mockups"
    }
}
```

### Generate Product Mockup

**POST** `/api/generate/mockup`

Generate a product mockup from an existing image.

**Headers:**
- `X-API-Key`: Your API key
- `X-User-ID`: User identifier
- `X-User-Tier`: User's subscription tier

**Option 1: File Upload**
```bash
curl -X POST \
  -H "X-API-Key: your-key" \
  -H "X-User-ID: user123" \
  -F "image=@my_image.png" \
  -F "product_type=shirt" \
  -F "original_prompt=Cool dragon design" \
  -F "format=base64" \
  http://localhost:8000/api/generate/mockup
```

**Option 2: JSON with Base64**
```json
{
    "image": "iVBORw0KGgoAAAANSUhEUgAA...",
    "product_type": "shirt",
    "original_prompt": "Cool dragon design",
    "format": "base64"
}
```

**Parameters:**
- `image`: Image file or base64 encoded image data (required)
- `product_type`: Product type from available list (default: "shirt")
- `original_prompt`: Original prompt used to generate the image (optional)
- `format`: Response format - "base64" or "file" (default: "base64")

**Response:**
```json
{
    "success": true,
    "mockup": "iVBORw0KGgoAAAANSUhEUgAA...",
    "product_type": "shirt",
    "metadata": {
        "generation_time": 15.3,
        "mockup_resolution": "1024x1024"
    },
    "woocommerce_sync": "initiated"
}
```

### Complete Product Workflow

**POST** `/api/generate/complete-product`

Generate image + mockup + WooCommerce product in one workflow.

**Body:**
```json
{
    "prompt": "A cool dragon design",
    "product_type": "shirt",
    "aspect_ratio": "1:1"
}
```

**Parameters:**
- `prompt`: Text description for image generation (required)
- `product_type`: Product type for mockup (required)
- `aspect_ratio`: Image aspect ratio (default: "1:1")

**Response:**
```json
{
    "success": true,
    "base_image": "iVBORw0KGgoAAAANSUhEUgAA...",
    "mockup": "iVBORw0KGgoAAAANSUhEUgAA...",
    "product_type": "shirt",
    "workflow_jobs": {
        "image_job_id": "job-123",
        "mockup_job_id": "job-124",
        "seo_job_id": "job-125",
        "woocommerce_job_id": "job-126"
    },
    "message": "Complete product generated successfully",
    "woocommerce_sync": "initiated"
}
```

### Check Job Status

**GET** `/api/job/status/<job_id>`

Check the status of a background job (mockup generation, WooCommerce sync, etc.).

**Response:**
```json
{
    "job_id": "job-123",
    "status": "completed",
    "progress": 100,
    "result": {
        "success": true,
        "image_bytes": "...",
        "metadata": {}
    },
    "created_at": "2024-01-01T00:00:00Z",
    "completed_at": "2024-01-01T00:01:30Z"
}
```

## 💰 Updated Credit System

### Credit Costs
- **Image Generation**: 1 credit
- **Sticker Creation**: 1 credit (or free tier allowance)
- **Image Editing**: 1 credit
- **Product Mockup**: 1 credit
- **Complete Product Workflow**: 2 credits (image + mockup)

### Enhanced Image Generation Response

The `/api/generate/image` endpoint now includes available product types:

```json
{
    "success": true,
    "image": "iVBORw0KGgoAAAANSUhEUgAA...",
    "metadata": {
        "generation_time": 12.5,
        "aspect_ratio": "1:1"
    },
    "available_product_types": ["shirt", "hoodie", "mug", "phone_case", "..."],
    "session_key": "session-uuid"
}
```

## 🔄 Complete Workflow Examples

### Example 1: Step-by-Step Product Creation

```python
import requests
import base64

headers = {
    'X-API-Key': 'your-api-key',
    'X-User-ID': 'user123',
    'X-User-Name': 'John Doe',
    'X-User-Tier': 'free'
}

# Step 1: Generate base image
image_response = requests.post(
    'http://localhost:8000/api/generate/image',
    headers=headers,
    json={
        'prompt': 'A fierce dragon breathing fire',
        'aspect_ratio': '1:1'
    }
)

image_data = image_response.json()
print(f"Image generated: {image_data['success']}")

# Step 2: Create t-shirt mockup
mockup_response = requests.post(
    'http://localhost:8000/api/generate/mockup',
    headers=headers,
    json={
        'image': image_data['image'],
        'product_type': 'shirt',
        'original_prompt': 'A fierce dragon breathing fire'
    }
)

mockup_data = mockup_response.json()
print(f"Mockup created: {mockup_data['success']}")

# Save both images
with open('dragon_art.png', 'wb') as f:
    f.write(base64.b64decode(image_data['image']))

with open('dragon_shirt_mockup.png', 'wb') as f:
    f.write(base64.b64decode(mockup_data['mockup']))
```

### Example 2: One-Call Complete Product

```python
# Generate complete product in one call
complete_response = requests.post(
    'http://localhost:8000/api/generate/complete-product',
    headers=headers,
    json={
        'prompt': 'A mystical unicorn in a forest',
        'product_type': 'hoodie'
    }
)

product_data = complete_response.json()

# Save base image and mockup
with open('unicorn_art.png', 'wb') as f:
    f.write(base64.b64decode(product_data['base_image']))

with open('unicorn_hoodie_mockup.png', 'wb') as f:
    f.write(base64.b64decode(product_data['mockup']))

print(f"Complete product workflow: {product_data['message']}")
print(f"WooCommerce sync: {product_data['woocommerce_sync']}")
```

### Example 3: Multiple Product Types

```python
# Generate one image and create multiple product mockups
base_image_response = requests.post(
    'http://localhost:8000/api/generate/image',
    headers=headers,
    json={'prompt': 'Cute kawaii cat character', 'aspect_ratio': '1:1'}
)

base_image = base_image_response.json()['image']
product_types = ['shirt', 'mug', 'phone_case', 'sticker']

mockups = {}
for product_type in product_types:
    mockup_response = requests.post(
        'http://localhost:8000/api/generate/mockup',
        headers=headers,
        json={
            'image': base_image,
            'product_type': product_type,
            'original_prompt': 'Cute kawaii cat character'
        }
    )
    
    if mockup_response.json()['success']:
        mockups[product_type] = mockup_response.json()['mockup']
        print(f"{product_type.title()} mockup created successfully")

# Save all mockups
for product_type, mockup_data in mockups.items():
    filename = f'kawaii_cat_{product_type}_mockup.png'
    with open(filename, 'wb') as f:
        f.write(base64.b64decode(mockup_data))
```

## 🛍️ WooCommerce Integration

When mockups are generated, if WooCommerce is configured, the system automatically:

1. **Creates Product**: Adds product to WooCommerce store
2. **Uploads Images**: Sets mockup as product image
3. **Generates Content**: Creates SEO-optimized title and description
4. **Sets Categories**: Assigns appropriate product categories
5. **Configures Variants**: Sets up size/color options where applicable

### WooCommerce Configuration

Add these to your `.env` file to enable WooCommerce integration:

```env
# WooCommerce Store Integration
WOOCOMMERCE_STORE_URL=https://your-store.com
WOOCOMMERCE_CONSUMER_KEY=ck_your_key_here
WOOCOMMERCE_CONSUMER_SECRET=cs_your_secret_here

# WordPress Credentials for Media Upload
WP_USERNAME=your_wp_username
WP_APP_PASSWORD=your_wp_app_password
```

## 🚦 Error Handling

### Common Error Scenarios

**Insufficient Credits:**
```json
{
    "error": "You've used your 10 monthly credits! More ways to earn FREE credits: Daily login bonuses, achievements, referrals. Ready to create without limits? Subscribe for more credits. Your credits reset in 15 days!"
}
```

**Invalid Product Type:**
```json
{
    "error": "Invalid product type. Available types: shirt, hoodie, mug, phone_case, notebook, pinback_button, magnet, tote_bag, poster, sticker, coasters, playmat, instant_film"
}
```

**Mockup Generation Failure:**
```json
{
    "error": "Failed to generate mockup",
    "details": "Service temporarily unavailable"
}
```

**Content Policy Violation:**
```json
{
    "error": "Content policy violation: Detected inappropriate content"
}
```

## 🔧 Installation & Setup

1. **Use Enhanced API File:**
```bash
cp api_with_mockups.py api.py
```

2. **Install Dependencies:**
```bash
pip install -r requirements_api.txt
```

3. **Configure Environment:**
```bash
cp env.example .env
# Edit .env with your API keys and configuration
```

4. **Initialize Database:**
```bash
python -c "from main import app, db; app.app_context().push(); db.create_all()"
```

5. **Start Enhanced API:**
```bash
python api_with_mockups.py
```

## 📊 Performance & Timing

### Expected Processing Times

- **Image Generation**: 5-15 seconds
- **Sticker Creation**: 8-20 seconds
- **Image Editing**: 10-25 seconds
- **Product Mockup**: 15-30 seconds
- **Complete Workflow**: 20-45 seconds

### Concurrent Request Handling

- Maximum 1 concurrent request per user
- Requests are queued automatically
- Job status can be checked via `/api/job/status/<job_id>`

## 🔐 Security Features

- **API Key Authentication**: Secure access control
- **Content Safety**: Automatic prompt validation
- **Credit Verification**: Atomic credit checking and deduction
- **Rate Limiting**: Prevents abuse and overload
- **User Suspension**: Automatic handling of policy violations

## 🎯 Migration from Bot

**Button Interactions → API Calls:**

| Bot Action | API Equivalent |
|----------------|----------------|
| Generate image → Click "T-Shirt" button | `POST /api/generate/complete-product` |
| Generate image → Click "Mug" button | `POST /api/generate/mockup` |
| Generate image → Click "Multiple Products" | Multiple `/api/generate/mockup` calls |

The API provides the same functionality but gives you programmatic control over the entire process.