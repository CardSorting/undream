"""
Mockup Generators - SOLID Principle Implementation
Generator implementations following the new mockup interface
"""

from .base_generator import BaseMockupGenerator
from .playmat_generators import PlaymatProductShowcaseGenerator, PlaymatLifestyleGenerator
from .apparel_generators import ShirtMockupGenerator, HoodieMockupGenerator, SweatshirtMockupGenerator
from .accessory_generators import (
    PhoneCaseMockupGenerator, PinbackButtonGenerator, 
    NotebookMockupGenerator, MugMockupGenerator,
    MagnetMockupGenerator, CoastersMockupGenerator, ToteBagMockupGenerator
)
from .print_generators import (
    PosterFramedGenerator, CanvasGalleryGenerator, BusinessCardMockupGenerator,
    InstantFilmMockupGenerator, ATCProductDisplayGenerator, ATCCollectionGenerator,
    PosterMockupGenerator
)
from .general_generator import GeneralProductGenerator

__all__ = [
    'BaseMockupGenerator',
    
    # Playmat generators
    'PlaymatProductShowcaseGenerator',
    'PlaymatLifestyleGenerator',
    
    # Apparel generators
    'ShirtMockupGenerator',
    'HoodieMockupGenerator',
    'SweatshirtMockupGenerator',
    
    # Accessory generators
    'PhoneCaseMockupGenerator',
    'PinbackButtonGenerator',
    'NotebookMockupGenerator',
    'MugMockupGenerator',
    'MagnetMockupGenerator',
    'CoastersMockupGenerator',
    'ToteBagMockupGenerator',
    
    # Print generators
    'PosterFramedGenerator',
    'CanvasGalleryGenerator',
    'BusinessCardMockupGenerator',
    'InstantFilmMockupGenerator',
    'ATCProductDisplayGenerator',
    'ATCCollectionGenerator',
    'PosterMockupGenerator',
    
    # General fallback
    'GeneralProductGenerator'
]