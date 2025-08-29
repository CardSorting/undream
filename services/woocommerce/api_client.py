"""
WooCommerce API Client - Handles WooCommerce REST API interactions
Follows Single Responsibility Principle for API operations
"""
import logging
from typing import Dict, Any, Optional, Tuple
from woocommerce import API

logger = logging.getLogger(__name__)

class WooCommerceAPIClient:
    """
    Handles WooCommerce REST API interactions
    Follows Single Responsibility Principle - only manages API communication
    """
    
    def __init__(self, store_url: str, consumer_key: str, consumer_secret: str):
        """
        Initialize WooCommerce API client
        
        Args:
            store_url: WooCommerce store URL
            consumer_key: WooCommerce consumer key
            consumer_secret: WooCommerce consumer secret
        """
        # Ensure URL has proper scheme
        if not store_url.startswith(('http://', 'https://')):
            store_url = f"https://{store_url}"
        
        self.store_url = store_url
        
        self.wcapi = API(
            url=store_url,
            consumer_key=consumer_key,
            consumer_secret=consumer_secret,
            version="wc/v3",
            wp_api=True,
            timeout=30
        )
        
        logger.info(f"WooCommerce API client initialized for {store_url}")
    
    def test_connection(self) -> bool:
        """
        Test WooCommerce API connection
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = self.wcapi.get("system_status")
            if response.status_code == 200:
                logger.info("WooCommerce API connection successful")
                return True
            elif response.status_code == 401:
                logger.error("WooCommerce authentication failed - check consumer key and secret")
                return False
            elif response.status_code == 404:
                logger.error("WooCommerce REST API not found - check if WooCommerce is installed and REST API is enabled")
                return False
            else:
                logger.error(f"WooCommerce API connection failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            logger.error(f"WooCommerce connection error: {e}")
            return False
    
    def create_product(self, product_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Create a new WooCommerce product
        
        Args:
            product_data: Product data dictionary
            
        Returns:
            Tuple of (success, product_info, error_message)
        """
        try:
            response = self.wcapi.post("products", product_data)
            
            if response.status_code == 201:
                product = response.json()
                logger.info(f"Successfully created WooCommerce product: {product['name']} (ID: {product['id']})")
                
                product_info = {
                    "product_id": product["id"],
                    "product_name": product["name"],
                    "product_url": product.get("permalink", f"{self.store_url}/product/{product.get('slug', product['id'])}"),
                    "price": product["regular_price"],
                    "status": "published",
                    "sku": product.get("sku", ""),
                    "categories": product.get("categories", [])
                }
                
                return True, product_info, None
                
            elif response.status_code == 404:
                error_msg = "WooCommerce REST API endpoints not accessible - check if WooCommerce is installed and REST API is enabled"
                logger.warning(error_msg)
                return False, None, error_msg
                
            elif response.status_code == 401:
                error_msg = "WooCommerce authentication failed - check consumer key and secret"
                logger.warning(error_msg)
                return False, None, error_msg
                
            else:
                error_msg = f"Failed to create WooCommerce product: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except Exception as e:
            error_msg = f"Error creating WooCommerce product: {e}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def get_product(self, product_id: int) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Get a WooCommerce product by ID
        
        Args:
            product_id: Product ID
            
        Returns:
            Tuple of (success, product_data, error_message)
        """
        try:
            response = self.wcapi.get(f"products/{product_id}")
            
            if response.status_code == 200:
                product = response.json()
                logger.info(f"Retrieved product: {product['name']} (ID: {product_id})")
                return True, product, None
            elif response.status_code == 404:
                error_msg = f"Product {product_id} not found"
                logger.warning(error_msg)
                return False, None, error_msg
            else:
                error_msg = f"Failed to get product {product_id}: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except Exception as e:
            error_msg = f"Error getting product {product_id}: {e}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def update_product(self, product_id: int, update_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Update a WooCommerce product
        
        Args:
            product_id: Product ID to update
            update_data: Data to update
            
        Returns:
            Tuple of (success, updated_product_data, error_message)
        """
        try:
            response = self.wcapi.put(f"products/{product_id}", update_data)
            
            if response.status_code == 200:
                product = response.json()
                logger.info(f"Successfully updated product: {product['name']} (ID: {product_id})")
                return True, product, None
            elif response.status_code == 404:
                error_msg = f"Product {product_id} not found for update"
                logger.warning(error_msg)
                return False, None, error_msg
            else:
                error_msg = f"Failed to update product {product_id}: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except Exception as e:
            error_msg = f"Error updating product {product_id}: {e}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def get_categories(self) -> Tuple[bool, Optional[list], Optional[str]]:
        """
        Get WooCommerce product categories
        
        Returns:
            Tuple of (success, categories_list, error_message)
        """
        try:
            response = self.wcapi.get("products/categories")
            
            if response.status_code == 200:
                categories = response.json()
                logger.info(f"Retrieved {len(categories)} categories")
                return True, categories, None
            else:
                error_msg = f"Failed to get categories: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except Exception as e:
            error_msg = f"Error getting categories: {e}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def create_category(self, category_data: Dict[str, Any]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Create a new WooCommerce product category
        
        Args:
            category_data: Category data dictionary
            
        Returns:
            Tuple of (success, category_info, error_message)
        """
        try:
            response = self.wcapi.post("products/categories", category_data)
            
            if response.status_code == 201:
                category = response.json()
                logger.info(f"Successfully created category: {category['name']} (ID: {category['id']})")
                return True, category, None
            else:
                error_msg = f"Failed to create category: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return False, None, error_msg
                
        except Exception as e:
            error_msg = f"Error creating category: {e}"
            logger.error(error_msg)
            return False, None, error_msg
    
    def get_store_info(self) -> Dict[str, Any]:
        """
        Get basic store information
        
        Returns:
            Dictionary with store information
        """
        return {
            "store_url": self.store_url,
            "api_version": "wc/v3",
            "timeout": 30
        }