"""
Complete Flask API for AI Image Generation Service with Mockup Support
Includes full bot feature parity including product mockup generation
"""

import os
import logging
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_login import login_required, current_user
from functools import wraps
import uuid
import asyncio
from io import BytesIO
import base64

# Import existing services
from api_config import APIConfig
from services.image_orchestration_service import ImageOrchestrationService
from services.woocommerce_service_v2 import WooCommerceService
from services.content_safety_service import ContentSafetyService
from services.persistent_session_service import PersistentSessionService
from services.auth_service import AuthService
from services.queue_manager import get_queue_manager
from services.database_service import DatabaseService
from services.api_credit_service import APICreditService
from main import app, db
from utils.rate_limiter import CollisionPrevention

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Enable CORS for all routes
CORS(app)

# Initialize services
config = APIConfig()
collision_prevention = CollisionPrevention()
content_safety = ContentSafetyService()
persistent_session = PersistentSessionService()
auth_service = AuthService()

# Initialize WooCommerce service if enabled
woocommerce_service = None
if config.woocommerce_enabled:
    try:
        logger.info("Initializing WooCommerce service...")
        woocommerce_service = WooCommerceService(
            config.woocommerce_store_url,
            config.woocommerce_consumer_key,
            config.woocommerce_consumer_secret,
            config.wp_username,
            config.wp_password
        )
        logger.info(f"WooCommerce integration enabled for {config.woocommerce_store_url}")
    except Exception as e:
        logger.error(f"Failed to initialize WooCommerce service: {e}")

# Initialize image service
image_service = ImageOrchestrationService(
    openai_api_key=config.replicate_api_token,
    fal_api_key=config.fal_api_key,
    woocommerce_service=woocommerce_service
)

# Initialize database service and credit service
database_service = DatabaseService()
credit_service = APICreditService(database_service)

# Initialize queue manager
queue_manager = get_queue_manager()

# Available product types for mockups
AVAILABLE_PRODUCT_TYPES = [
    "shirt", "hoodie", "mug", "phone_case", "notebook", "pinback_button",
    "magnet", "tote_bag", "poster", "sticker", "coasters", "playmat", "instant_film"
]

def require_auth(f):
    """Decorator to require authentication (Flask-Login or API key)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # First try Flask-Login authentication
        if current_user.is_authenticated:
            return f(*args, **kwargs)
        
        # Fall back to API key authentication for backward compatibility
        api_key = request.headers.get('X-API-Key')
        if api_key:
            api_keys = app.config.get('API_KEYS', {})
            if api_key in api_keys:
                # Authenticate with API key
                result = auth_service.authenticate_with_api_key(api_key)
                if result['success']:
                    return f(*args, **kwargs)
        
        return jsonify({'error': 'Authentication required'}), 401
    return decorated_function

def get_user_from_request():
    """Extract user information from request"""
    # First try to get user from Flask-Login
    if current_user.is_authenticated:
        return current_user.user_id, current_user.username, 'free'  # Default tier
    
    # Fall back to API key authentication
    api_key = request.headers.get('X-API-Key')
    api_keys = app.config.get('API_KEYS', {})
    user_id = request.headers.get('X-User-ID', api_keys.get(api_key, 'anonymous'))
    user_name = request.headers.get('X-User-Name', user_id)
    user_tier = request.headers.get('X-User-Tier', 'free')
    return user_id, user_name, user_tier

def await_async(coroutine):
    """Helper function to run async code in sync context"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coroutine)
    finally:
        loop.close()

# Enhanced credit service with mockup support
class EnhancedAPICreditService(APICreditService):
    def _get_command_cost(self, command_type: str, user_tier: str = "free") -> int:
        """Get the cost for a specific command type including mockups"""
        costs = {
            "standard": 1,
            "sticker": 1,
            "mockup": 1,
            "complete_product": 2  # Image + mockup
        }
        
        if command_type == "sticker" and user_tier == "free":
            return 1  # Free users still pay 1 credit but get limited usage
        
        return costs.get(command_type, 1)

# Replace the basic credit service with enhanced version
credit_service = EnhancedAPICreditService(database_service)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Image Generator API with Mockups',
        'version': '1.1.0',
        'features': ['image_generation', 'image_editing', 'sticker_creation', 'mockup_generation', 'woocommerce_sync']
    }), 200

@app.route('/api/product-types', methods=['GET'])
@require_auth
def get_product_types():
    """Get available product types for mockup generation"""
    return jsonify({
        'product_types': AVAILABLE_PRODUCT_TYPES,
        'descriptions': {
            'shirt': 'T-shirt mockups',
            'hoodie': 'Hoodie mockups',
            'mug': 'Coffee mug mockups',
            'phone_case': 'Phone case mockups',
            'notebook': 'Notebook cover mockups',
            'pinback_button': 'Button/pin mockups',
            'magnet': 'Refrigerator magnet mockups',
            'tote_bag': 'Tote bag mockups',
            'poster': 'Poster mockups',
            'sticker': 'Sticker mockups',
            'coasters': 'Drink coaster sets',
            'playmat': 'Gaming playmat mockups',
            'instant_film': 'Instant photo mockups'
        }
    }), 200

@app.route('/api/credits', methods=['GET'])
@require_auth
def get_credits():
    """Get user's credit information"""
    user_id, user_name, user_tier = get_user_from_request()
    
    try:
        credit_info = credit_service.get_user_credits_info(str(user_id), user_name, user_tier)
        return jsonify(credit_info), 200
    except Exception as e:
        logger.error(f"Error getting credits for user {user_id}: {e}")
        return jsonify({'error': 'Failed to get credit information'}), 500

@app.route('/api/daily-bonus', methods=['POST'])
@require_auth
def claim_daily_bonus():
    """Claim daily bonus credits"""
    user_id, user_name, user_tier = get_user_from_request()
    
    try:
        success, message = credit_service.claim_daily_bonus(str(user_id), user_name)
        return jsonify({'success': success, 'message': message}), 200
    except Exception as e:
        logger.error(f"Error claiming daily bonus for user {user_id}: {e}")
        return jsonify({'error': 'Failed to claim daily bonus'}), 500

@app.route('/api/generate/image', methods=['POST'])
@require_auth
def generate_image():
    """Generate an image from a text prompt"""
    user_id, user_name, user_tier = get_user_from_request()
    
    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({'error': 'Prompt is required'}), 400
    
    prompt = data['prompt']
    aspect_ratio = data.get('aspect_ratio', '1:1')
    include_session = data.get('include_session', False)
    
    # Check credits
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(str(user_id), user_name, "standard", user_tier)
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    if not collision_prevention.can_make_request(user_id):
        return jsonify({'error': 'Request already in progress. Please wait.'}), 429
    
    collision_prevention.start_request(user_id)
    
    try:
        # Content safety validation
        is_safe, safety_error, violation_severity = content_safety.validate_prompt(prompt, str(user_id))
        
        is_suspended, suspension_msg = content_safety.is_user_suspended(str(user_id))
        if is_suspended:
            return jsonify({'error': f'Account suspended: {suspension_msg}'}), 403
        
        if not is_safe:
            return jsonify({'error': f'Content policy violation: {safety_error}'}), 400
        
        if len(prompt) > 1000:
            return jsonify({'error': 'Prompt too long (max 1000 characters)'}), 400
        
        if len(prompt.strip()) < 3:
            return jsonify({'error': 'Prompt too short (min 3 characters)'}), 400
        
        # Generate image
        job_id = await_async(queue_manager.create_image(
            user_id=user_id,
            user_name=user_name,
            prompt=prompt,
            aspect_ratio=aspect_ratio
        ))
        
        result = await_async(queue_manager.wait_for_job_completion(job_id, timeout=120.0))
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to generate image') if result else 'Job timed out'
            credit_service.refund_credits(str(user_id), user_name, "standard", user_tier)
            return jsonify({'error': error_msg}), 500
        
        image_bytes = result['image_bytes']
        metadata = result.get('metadata', {})
        
        if not image_bytes:
            credit_service.refund_credits(str(user_id), user_name, "standard", user_tier)
            return jsonify({'error': 'Failed to generate image'}), 500
        
        # Store in session if requested
        session_key = None
        if include_session:
            with app.app_context():
                session_key = await_async(persistent_session.create_session(
                    user_id, user_name, None, prompt
                ))
                if session_key:
                    image_id = await_async(persistent_session.store_generated_image(
                        user_id, user_name, session_key, prompt, image_bytes, aspect_ratio, metadata
                    ))
                    logger.info(f"Stored image {image_id} in session {session_key}")
        
        # Return response
        response_format = data.get('format', 'base64')
        if response_format == 'base64':
            image_b64 = base64.b64encode(image_bytes).decode('utf-8')
            response_data = {
                'success': True,
                'image': image_b64,
                'metadata': metadata,
                'available_product_types': AVAILABLE_PRODUCT_TYPES
            }
            if session_key:
                response_data['session_key'] = session_key
            return jsonify(response_data), 200
        else:
            return send_file(
                BytesIO(image_bytes),
                mimetype='image/png',
                as_attachment=True,
                download_name='generated_image.png'
            )
    
    except Exception as e:
        logger.error(f"Error in generate_image: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    
    finally:
        collision_prevention.complete_request(user_id)

@app.route('/api/generate/mockup', methods=['POST'])
@require_auth
def generate_mockup():
    """Generate product mockup from existing image"""
    user_id, user_name, user_tier = get_user_from_request()
    
    # Handle both file upload and JSON with base64
    if 'image' in request.files:
        # File upload format
        image_file = request.files['image']
        image_bytes = image_file.read()
        product_type = request.form.get('product_type', 'shirt')
        original_prompt = request.form.get('original_prompt', '')
        response_format = request.form.get('format', 'base64')
    else:
        # JSON format
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'Image is required (base64 encoded or file upload)'}), 400
        
        try:
            image_bytes = base64.b64decode(data['image'])
        except Exception:
            return jsonify({'error': 'Invalid base64 image data'}), 400
        
        product_type = data.get('product_type', 'shirt')
        original_prompt = data.get('original_prompt', '')
        response_format = data.get('format', 'base64')
    
    # Validate product type
    if product_type not in AVAILABLE_PRODUCT_TYPES:
        return jsonify({
            'error': f'Invalid product type. Available types: {", ".join(AVAILABLE_PRODUCT_TYPES)}'
        }), 400
    
    # Check credits for mockup
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(
        str(user_id), user_name, "mockup", user_tier
    )
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    if not collision_prevention.can_make_request(user_id):
        return jsonify({'error': 'Request already in progress. Please wait.'}), 429
    
    collision_prevention.start_request(user_id)
    
    try:
        # Generate mockup using queue system
        job_id = await_async(queue_manager.create_mockup(
            user_id=user_id,
            user_name=user_name,
            base_image_bytes=image_bytes,
            product_category=product_type,
            user_prompt=original_prompt,
            aspect_ratio="1:1"
        ))
        
        # Wait for completion
        result = await_async(queue_manager.wait_for_job_completion(job_id, timeout=180.0))
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to generate mockup') if result else 'Job timed out'
            credit_service.refund_credits(str(user_id), user_name, "mockup", user_tier)
            return jsonify({'error': error_msg}), 500
        
        mockup_bytes = result['image_bytes']
        metadata = result.get('metadata', {})
        
        if not mockup_bytes:
            credit_service.refund_credits(str(user_id), user_name, "mockup", user_tier)
            return jsonify({'error': 'Failed to generate mockup'}), 500
        
        # Return mockup
        if response_format == 'base64':
            mockup_b64 = base64.b64encode(mockup_bytes).decode('utf-8')
            return jsonify({
                'success': True,
                'mockup': mockup_b64,
                'product_type': product_type,
                'metadata': metadata,
                'woocommerce_sync': 'initiated' if woocommerce_service else 'disabled'
            }), 200
        else:
            return send_file(
                BytesIO(mockup_bytes),
                mimetype='image/png',
                as_attachment=True,
                download_name=f'{product_type}_mockup.png'
            )
    
    except Exception as e:
        logger.error(f"Error in generate_mockup: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    
    finally:
        collision_prevention.complete_request(user_id)

@app.route('/api/generate/complete-product', methods=['POST'])
@require_auth
def generate_complete_product():
    """Generate image + mockup + WooCommerce product in one workflow"""
    user_id, user_name, user_tier = get_user_from_request()
    
    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({'error': 'Prompt is required'}), 400
    
    prompt = data['prompt']
    product_type = data.get('product_type', 'shirt')
    aspect_ratio = data.get('aspect_ratio', '1:1')
    
    # Validate product type
    if product_type not in AVAILABLE_PRODUCT_TYPES:
        return jsonify({
            'error': f'Invalid product type. Available types: {", ".join(AVAILABLE_PRODUCT_TYPES)}'
        }), 400
    
    # Check credits for complete workflow (image + mockup)
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(
        str(user_id), user_name, "complete_product", user_tier
    )
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    if not collision_prevention.can_make_request(user_id):
        return jsonify({'error': 'Request already in progress. Please wait.'}), 429
    
    collision_prevention.start_request(user_id)
    
    try:
        # Content safety validation
        is_safe, safety_error, violation_severity = content_safety.validate_prompt(prompt, str(user_id))
        
        is_suspended, suspension_msg = content_safety.is_user_suspended(str(user_id))
        if is_suspended:
            return jsonify({'error': f'Account suspended: {suspension_msg}'}), 403
        
        if not is_safe:
            return jsonify({'error': f'Content policy violation: {safety_error}'}), 400
        
        # Step 1: Generate base image
        image_job_id = await_async(queue_manager.create_image(
            user_id=user_id,
            user_name=user_name,
            prompt=prompt,
            aspect_ratio=aspect_ratio
        ))
        
        image_result = await_async(queue_manager.wait_for_job_completion(image_job_id, timeout=120.0))
        if not image_result or not image_result.get('success'):
            credit_service.refund_credits(str(user_id), user_name, "complete_product", user_tier)
            return jsonify({'error': 'Failed to generate base image'}), 500
        
        image_bytes = image_result['image_bytes']
        
        # Step 2: Create complete product workflow (mockup + SEO + WooCommerce)
        workflow_jobs = await_async(queue_manager.create_complete_product_workflow(
            user_id=user_id,
            user_name=user_name,
            base_image_bytes=image_bytes,
            product_category=product_type,
            original_prompt=prompt,
            aspect_ratio=aspect_ratio
        ))
        
        # Wait for mockup completion (optional - can return immediately for async processing)
        mockup_result = None
        if 'mockup_job_id' in workflow_jobs:
            try:
                mockup_result = await_async(queue_manager.wait_for_job_completion(
                    workflow_jobs['mockup_job_id'], timeout=180.0
                ))
            except asyncio.TimeoutError:
                logger.info(f"Mockup still processing for user {user_id}, will complete in background")
        
        # Prepare response
        response_data = {
            'success': True,
            'base_image': base64.b64encode(image_bytes).decode(),
            'product_type': product_type,
            'workflow_jobs': workflow_jobs,
            'message': 'Product workflow initiated successfully',
            'woocommerce_sync': 'initiated' if woocommerce_service else 'disabled'
        }
        
        # Include mockup if completed
        if mockup_result and mockup_result.get('success') and mockup_result.get('image_bytes'):
            response_data['mockup'] = base64.b64encode(mockup_result['image_bytes']).decode()
            response_data['message'] = 'Complete product generated successfully'
        else:
            response_data['message'] += '. Mockup and WooCommerce sync in progress.'
        
        return jsonify(response_data), 200
    
    except Exception as e:
        logger.error(f"Error in generate_complete_product: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    
    finally:
        collision_prevention.complete_request(user_id)

@app.route('/api/generate/sticker', methods=['POST'])
@require_auth
def generate_sticker():
    """Generate a sticker from a text prompt"""
    user_id, user_name, user_tier = get_user_from_request()
    
    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({'error': 'Prompt is required'}), 400
    
    prompt = data['prompt']
    
    # Check credits for stickers
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(str(user_id), user_name, "sticker", user_tier)
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    if not collision_prevention.can_make_request(user_id):
        return jsonify({'error': 'Request already in progress. Please wait.'}), 429
    
    collision_prevention.start_request(user_id)
    
    try:
        # Content safety validation
        is_safe, safety_error, violation_severity = content_safety.validate_prompt(prompt, str(user_id))
        
        is_suspended, suspension_msg = content_safety.is_user_suspended(str(user_id))
        if is_suspended:
            return jsonify({'error': f'Account suspended: {suspension_msg}'}), 403
        
        if not is_safe:
            return jsonify({'error': f'Content policy violation: {safety_error}'}), 400
        
        if len(prompt.strip()) < 3:
            return jsonify({'error': 'Prompt too short (min 3 characters)'}), 400
        
        # Generate sticker
        job_id = await_async(queue_manager.create_sticker(
            user_id=user_id,
            user_name=user_name,
            prompt=prompt
        ))
        
        result = await_async(queue_manager.wait_for_job_completion(job_id, timeout=120.0))
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to generate sticker') if result else 'Job timed out'
            credit_service.refund_credits(str(user_id), user_name, "sticker", user_tier)
            return jsonify({'error': error_msg}), 500
        
        sticker_data = result['image_bytes']
        
        if not sticker_data:
            credit_service.refund_credits(str(user_id), user_name, "sticker", user_tier)
            return jsonify({'error': 'Failed to generate sticker'}), 500
        
        # Return sticker
        response_format = data.get('format', 'base64')
        if response_format == 'base64':
            sticker_b64 = base64.b64encode(sticker_data).decode('utf-8')
            return jsonify({
                'success': True,
                'sticker': sticker_b64,
                'format': 'webp'
            }), 200
        else:
            return send_file(
                BytesIO(sticker_data),
                mimetype='image/webp',
                as_attachment=True,
                download_name='sticker.webp'
            )
    
    except Exception as e:
        logger.error(f"Error in generate_sticker: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    
    finally:
        collision_prevention.complete_request(user_id)

@app.route('/api/edit/image', methods=['POST'])
@require_auth
def edit_image():
    """Edit an uploaded image using AI"""
    user_id, user_name, user_tier = get_user_from_request()
    
    if 'image' not in request.files:
        return jsonify({'error': 'Image file is required'}), 400
    
    image_file = request.files['image']
    prompt = request.form.get('prompt')
    
    if not prompt:
        return jsonify({'error': 'Edit prompt is required'}), 400
    
    # Check credits
    can_afford, credit_message, cost = credit_service.atomic_check_and_deduct_credits(str(user_id), user_name, "standard", user_tier)
    if not can_afford:
        return jsonify({'error': credit_message}), 402
    
    if not collision_prevention.can_make_request(user_id):
        return jsonify({'error': 'Request already in progress. Please wait.'}), 429
    
    collision_prevention.start_request(user_id)
    
    try:
        # Content safety validation
        is_safe, safety_error, violation_severity = content_safety.validate_prompt(prompt, str(user_id))
        
        is_suspended, suspension_msg = content_safety.is_user_suspended(str(user_id))
        if is_suspended:
            return jsonify({'error': f'Account suspended: {suspension_msg}'}), 403
        
        if not is_safe:
            return jsonify({'error': f'Content policy violation: {safety_error}'}), 400
        
        if len(prompt.strip()) < 3:
            return jsonify({'error': 'Prompt too short (min 3 characters)'}), 400
        
        # Process uploaded image
        image_bytes = image_file.read()
        
        # Create mock attachment for processing
        class MockAttachment:
            def __init__(self, filename, content):
                self.filename = filename
                self.content = content
                
            async def read(self):
                return self.content
        
        mock_attachment = MockAttachment(image_file.filename, image_bytes)
        processed_images, error = await_async(image_service.process_attachments([mock_attachment]))
        
        if error:
            return jsonify({'error': error}), 400
        
        primary_image = processed_images[0]
        
        # Edit image using queue system
        job_id = await_async(queue_manager.edit_image(
            user_id=user_id,
            user_name=user_name,
            prompt=prompt,
            processed_images=[primary_image],
            mask_file_id=None
        ))
        
        result = await_async(queue_manager.wait_for_job_completion(job_id, timeout=120.0))
        
        if not result or not result.get('success'):
            error_msg = result.get('error', 'Failed to edit image') if result else 'Job timed out'
            credit_service.refund_credits(str(user_id), user_name, "standard", user_tier)
            return jsonify({'error': error_msg}), 500
        
        edited_image_bytes = result['image_bytes']
        metadata = result.get('metadata', {})
        
        if not edited_image_bytes:
            credit_service.refund_credits(str(user_id), user_name, "standard", user_tier)
            return jsonify({'error': 'Failed to edit image'}), 500
        
        # Return edited image
        response_format = request.form.get('format', 'base64')
        if response_format == 'base64':
            image_b64 = base64.b64encode(edited_image_bytes).decode('utf-8')
            return jsonify({
                'success': True,
                'image': image_b64,
                'metadata': metadata,
                'available_product_types': AVAILABLE_PRODUCT_TYPES
            }), 200
        else:
            return send_file(
                BytesIO(edited_image_bytes),
                mimetype='image/png',
                as_attachment=True,
                download_name='edited_image.png'
            )
    
    except Exception as e:
        logger.error(f"Error in edit_image: {e}")
        return jsonify({'error': 'Internal server error'}), 500
    
    finally:
        collision_prevention.complete_request(user_id)

@app.route('/api/job/status/<job_id>', methods=['GET'])
@require_auth
def get_job_status(job_id):
    """Get status of a background job"""
    try:
        status = await_async(queue_manager.get_job_status(job_id))
        if status:
            return jsonify(status), 200
        else:
            return jsonify({'error': 'Job not found'}), 404
    except Exception as e:
        logger.error(f"Error getting job status: {e}")
        return jsonify({'error': 'Failed to get job status'}), 500

# Initialize services on first request
def initialize_services():
    """Initialize services that require async setup"""
    try:
        from services.image_editing_service import ImageEditingService
        from services.seo_optimization_service import SEOOptimizationService
        
        editing_service = ImageEditingService(config.fal_api_key)
        seo_service = SEOOptimizationService()
        
        await_async(queue_manager.initialize(
            image_service=image_service,
            woocommerce_service=woocommerce_service,
            editing_service=editing_service,
            seo_service=seo_service,
            wordpress_media_service=getattr(image_service, 'wordpress_media_service', None)
        ))
        logger.info("Services initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")

@app.before_first_request  
def init_app():
    initialize_services()

if __name__ == "__main__":
    logger.info("Starting AI Image Generator API with Mockup Support...")
    app.run(debug=True, host=config.api_host, port=config.api_port)