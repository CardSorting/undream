"""
Product Types Package - Extensible Product Factories
Each product type has its own specialized factory following the Strategy Pattern
"""

from .base_product import BaseProductFactory
from .playmat_factory import PlaymatFactory  
from .atc_factory import ATCFactory
from .shirt_factory import ShirtFactory
from .hoodie_factory import HoodieFactory
from .sweatshirt_factory import SweatshirtFactory
from .phone_case_factory import PhoneCaseFactory
from .notebook_factory import NotebookFactory
from .mug_factory import MugFactory
from .pinback_button_factory import PinbackButtonFactory
from .sticker_factory import StickerFactory
from .business_card_factory import BusinessCardFactory
from .instant_film_factory import InstantFilmFactory
from .magnet_factory import MagnetFactory
from .poster_factory import PosterFactory
from .tote_bag_factory import ToteBagFactory
from .coasters_factory import CoastersFactory

__all__ = [
    'BaseProductFactory', 
    'PlaymatFactory', 
    'ATCFactory',
    'ShirtFactory',
    'HoodieFactory', 
    'SweatshirtFactory',
    'PhoneCaseFactory',
    'NotebookFactory',
    'MugFactory',
    'PinbackButtonFactory',
    'StickerFactory',
    'BusinessCardFactory',
    'InstantFilmFactory',
    'MagnetFactory',
    'PosterFactory',
    'ToteBagFactory',
    'CoastersFactory'
]