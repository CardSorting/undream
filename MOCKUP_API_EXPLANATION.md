# How Mockup Generation Works in the API

## Overview

The original bot uses a sophisticated mockup system that generates product visualizations (t-shirts, mugs, phone cases, etc.) from the generated images. Here's how it works and how it's handled in the API conversion:

## Bot Mockup Flow

1. **Image Generation**: User generates an image with `/image` command
2. **Button Display**: Bot shows interactive buttons for different product types (T-shirt, Hoodie, Mug, etc.)
3. **Button Click**: User clicks a product button (e.g., "T-Shirt")
4. **Mockup Creation**: System creates a realistic product mockup using the generated image
5. **WooCommerce Integration**: Product is automatically created in WooCommerce store
6. **Result Display**: Mockup image is shown to the user

## How This Translates to API

Since the API doesn't have interactive buttons, mockup generation is handled differently:

### Option 1: Automatic Mockup Generation
The API can automatically generate mockups for popular product types after image generation:

```json
{
  "prompt": "A cool dragon design",
  "aspect_ratio": "1:1",
  "generate_mockups": true,
  "mockup_types": ["shirt", "mug", "phone_case"]
}
```

### Option 2: Separate Mockup Endpoint
Create mockups on-demand via a separate API endpoint:

```bash
POST /api/generate/mockup
```

### Option 3: Complete Product Workflow
Generate image + mockup + WooCommerce product in one call:

```bash
POST /api/generate/complete-product
```

## Current API Implementation

The current API conversion **does not include mockup functionality** in the main endpoints because:

1. **Interactive Nature**: The original system relied on interactive buttons for user choice
2. **Credit System**: Each mockup requires separate credits
3. **Complexity**: Mockups involve multiple services (image generation, mockup creation, WooCommerce sync)

## Adding Mockup Support

To add mockup functionality to the API, you would need to:

### 1. Add Mockup Endpoint

```python
@app.route('/api/generate/mockup', methods=['POST'])
@require_api_key
def generate_mockup():
    """Generate product mockup from existing image"""
    user_id, user_name, user_tier = get_user_from_request()
    
    # Handle file upload or base64 image
    if 'image' in request.files:
        image_file = request.files['image']
        image_bytes = image_file.read()
    else:
        data = request.get_json()
        image_bytes = base64.b64decode(data['image'])
    
    product_type = request.form.get('product_type', 'shirt')
    original_prompt = request.form.get('original_prompt', '')
    
    # Check credits for mockup
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(
        str(user_id), user_name, "mockup", user_tier
    )
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    # Generate mockup using queue system
    job_id = await_async(queue_manager.create_mockup(
        user_id=user_id,
        user_name=user_name,
        base_image_bytes=image_bytes,
        product_category=product_type,
        user_prompt=original_prompt,
        aspect_ratio="1:1"
    ))
    
    # Wait for completion and return result
    result = await_async(queue_manager.wait_for_job_completion(job_id, timeout=120.0))
    
    if result and result.get('success'):
        mockup_bytes = result['image_bytes']
        mockup_b64 = base64.b64encode(mockup_bytes).decode('utf-8')
        return jsonify({
            'success': True,
            'mockup': mockup_b64,
            'product_type': product_type,
            'metadata': result.get('metadata', {})
        }), 200
    else:
        # Refund credits on failure
        credit_service.refund_credits(str(user_id), user_name, "mockup", user_tier)
        return jsonify({'error': 'Failed to generate mockup'}), 500
```

### 2. Add Complete Product Workflow

```python
@app.route('/api/generate/complete-product', methods=['POST'])
@require_api_key
def generate_complete_product():
    """Generate image + mockup + WooCommerce product"""
    user_id, user_name, user_tier = get_user_from_request()
    
    data = request.get_json()
    prompt = data['prompt']
    product_type = data['product_type']
    
    # Check credits (image + mockup)
    total_cost = 2  # 1 for image + 1 for mockup
    if not has_sufficient_credits(user_id, user_name, user_tier, total_cost):
        return jsonify({'error': 'Insufficient credits'}), 402
    
    # Step 1: Generate base image
    image_job_id = await_async(queue_manager.create_image(
        user_id=user_id,
        user_name=user_name,
        prompt=prompt,
        aspect_ratio="1:1"
    ))
    
    image_result = await_async(queue_manager.wait_for_job_completion(image_job_id))
    if not image_result or not image_result.get('success'):
        return jsonify({'error': 'Failed to generate base image'}), 500
    
    # Step 2: Create complete product workflow (mockup + SEO + WooCommerce)
    workflow_jobs = await_async(queue_manager.create_complete_product_workflow(
        user_id=user_id,
        user_name=user_name,
        base_image_bytes=image_result['image_bytes'],
        product_category=product_type,
        original_prompt=prompt,
        aspect_ratio="1:1"
    ))
    
    return jsonify({
        'success': True,
        'base_image': base64.b64encode(image_result['image_bytes']).decode(),
        'workflow_jobs': workflow_jobs,
        'message': 'Product workflow initiated. Mockup and WooCommerce sync in progress.'
    }), 200
```

### 3. Update Credit Service

Add mockup cost handling to the API credit service:

```python
def _get_command_cost(self, command_type: str, user_tier: str = "free") -> int:
    """Get the cost for a specific command type"""
    costs = {
        "standard": 1,
        "sticker": 1,
        "mockup": 1,  # Add mockup cost
        "complete_product": 2  # Image + mockup
    }
    return costs.get(command_type, 1)
```

## Product Types Available

The system supports these product types for mockups:

- `shirt` - T-shirt mockups
- `hoodie` - Hoodie mockups  
- `mug` - Coffee mug mockups
- `phone_case` - Phone case mockups
- `notebook` - Notebook cover mockups
- `pinback_button` - Button/pin mockups
- `magnet` - Refrigerator magnet mockups
- `tote_bag` - Tote bag mockups
- `poster` - Poster mockups
- `sticker` - Sticker mockups
- `coasters` - Drink coaster sets
- `playmat` - Gaming playmat mockups
- `instant_film` - Instant photo mockups

## Example API Usage With Mockups

```python
import requests
import base64

# 1. Generate base image
response = requests.post(
    'http://localhost:8000/api/generate/image',
    headers={'X-API-Key': 'your-key', 'X-User-ID': 'user123'},
    json={'prompt': 'Cool dragon design', 'aspect_ratio': '1:1'}
)

image_data = response.json()

# 2. Create t-shirt mockup
mockup_response = requests.post(
    'http://localhost:8000/api/generate/mockup',
    headers={'X-API-Key': 'your-key', 'X-User-ID': 'user123'},
    json={
        'image': image_data['image'],  # base64 image from step 1
        'product_type': 'shirt',
        'original_prompt': 'Cool dragon design'
    }
)

mockup_data = mockup_response.json()
print(f"Mockup created: {mockup_data['success']}")

# 3. Or generate complete product in one call
complete_response = requests.post(
    'http://localhost:8000/api/generate/complete-product',
    headers={'X-API-Key': 'your-key', 'X-User-ID': 'user123'},
    json={
        'prompt': 'Cool dragon design',
        'product_type': 'shirt'
    }
)
```

## Recommendation

For your use case, I recommend implementing **Option 2: Separate Mockup Endpoint** because:

1. **Flexibility**: Users can choose which products to create mockups for
2. **Cost Control**: Users only pay for mockups they actually want
3. **Simplicity**: Clean separation between image generation and mockup creation
4. **Scalability**: Easy to add new product types later

The current API implementation provides the foundation - you just need to add the mockup endpoint using the existing queue system and services.