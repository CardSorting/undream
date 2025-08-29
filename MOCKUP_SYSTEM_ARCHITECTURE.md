# Mockup System V2 - SOLID-Compliant Architecture

## Overview

The Mockup System V2 is a complete refactor of the fragmented mockup generation system, implementing SOLID principles and clean architecture patterns. This system replaces the previous scattered components with a unified, maintainable, and extensible solution.

## Architecture Principles

### SOLID Compliance

1. **Single Responsibility Principle (SRP)**
   - Each component has one clear purpose
   - `MockupExecutor` only handles execution
   - `MockupRegistry` only manages generator registration
   - `MockupValidator` only handles validation

2. **Open/Closed Principle (OCP)**
   - System is open for extension, closed for modification
   - New generators can be added without changing existing code
   - Strategy pattern allows new generation approaches

3. **Liskov Substitution Principle (LSP)**
   - All generators implement `MockupGeneratorInterface`
   - Generators are completely interchangeable
   - Base classes can be replaced with derived classes

4. **Interface Segregation Principle (ISP)**
   - Multiple focused interfaces instead of monolithic ones
   - `MockupContextInterface`, `MockupGeneratorInterface`, etc.
   - Clients depend only on interfaces they use

5. **Dependency Inversion Principle (DIP)**
   - High-level modules don't depend on low-level modules
   - Both depend on abstractions (interfaces)
   - Easy testing and mocking

## System Components

### Core Components

```
services/mockup/
├── __init__.py                 # Public API exports
├── models.py                   # Data models and enums
├── interfaces.py               # SOLID-compliant interfaces
├── core.py                     # Orchestrator and Executor
├── registry.py                 # Generator registry
├── queue.py                    # Priority job queue
├── validators.py               # Validation logic
├── processors.py               # Image and metadata processing
├── strategies.py               # Strategy pattern implementations
├── factories.py                # Factory pattern implementations
├── adapter.py                  # Legacy system adapter
├── migration_service.py        # Migration coordination
├── integration_service.py      # System integration
└── generators/                 # Generator implementations
    ├── __init__.py
    ├── base_generator.py       # Abstract base generator
    ├── playmat_generators.py   # Playmat-specific generators
    ├── apparel_generators.py   # Clothing generators
    ├── accessory_generators.py # Accessory generators
    ├── print_generators.py     # Print product generators
    └── general_generator.py    # Fallback generator
```

### Data Flow

```
User Request
    ↓
MockupSystemV2 (Entry Point)
    ↓
IntegrationService (System Coordination)
    ↓
MockupOrchestrator (Process Orchestration)
    ↓
MockupValidator (Input Validation)
    ↓
MockupRegistry (Generator Selection)
    ↓
MockupExecutor (Job Execution)
    ↓
MockupGenerator (Image Generation)
    ↓
MockupProcessor (Result Processing)
    ↓
MockupResult (Output)
```

## Component Details

### 1. MockupSystemV2 (Entry Point)
- **Purpose**: Main API for mockup generation
- **Location**: `services/mockup_system_v2.py`
- **Responsibilities**: Public interface, backward compatibility

### 2. MockupOrchestrator (Core)
- **Purpose**: Orchestrates the complete generation process
- **Location**: `services/mockup/core.py`
- **Responsibilities**: Workflow coordination, error handling, metrics

### 3. MockupRegistry (Registry)
- **Purpose**: Manages generator registration and discovery
- **Location**: `services/mockup/registry.py`
- **Responsibilities**: Generator lifecycle, selection algorithms

### 4. MockupExecutor (Execution)
- **Purpose**: Executes generation jobs with error handling
- **Location**: `services/mockup/core.py`
- **Responsibilities**: Job execution, metrics collection, retry logic

### 5. MockupGenerators (Implementation)
- **Purpose**: Specialized generators for each product type
- **Location**: `services/mockup/generators/`
- **Responsibilities**: Category-specific mockup generation

### 6. MockupQueue (Concurrency)
- **Purpose**: Priority-based job queue with concurrency control
- **Location**: `services/mockup/queue.py`
- **Responsibilities**: Job scheduling, priority management, resource control

### 7. MockupValidator (Validation)
- **Purpose**: Validates contexts, jobs, and results
- **Location**: `services/mockup/validators.py`
- **Responsibilities**: Input validation, error prevention

### 8. MockupProcessor (Processing)
- **Purpose**: Image and metadata processing
- **Location**: `services/mockup/processors.py`
- **Responsibilities**: Result enhancement, format conversion

## Supported Product Types

### Gaming Products
- **Playmats** (16:9, 21:9) - Gaming table mats
- **Artist Trading Cards** (9:16) - Collectible art cards

### Apparel
- **T-Shirts** (1:1, 16:9, 9:16) - Casual wear
- **Hoodies** (1:1, 16:9, 9:16) - Streetwear hoodies
- **Sweatshirts** (1:1, 16:9, 9:16) - Comfortable sweatshirts

### Accessories
- **Phone Cases** (9:16, 4:3, 1:1) - Mobile accessories
- **Pinback Buttons** (1:1, 4:3) - Collectible badges
- **Stickers** (1:1, 16:9, 4:3) - Vinyl decals
- **Notebooks** (9:16, 4:3, 1:1) - Journals and planners
- **Mugs** (16:9, 1:1, 4:3) - Drinkware

### Print Products
- **Posters** (16:9, 9:16, 4:3) - Wall art
- **Canvas Prints** (16:9, 9:16, 1:1) - Gallery art
- **Business Cards** (16:9, 1:1, 4:3) - Professional cards
- **Instant Film** (1:1, 9:16, 4:3) - Vintage prints

### General
- **General Products** (All ratios) - Fallback category

## Usage Examples

### Basic Usage
```python
from services.mockup_system_v2 import MockupSystemV2

# Create system
system = MockupSystemV2(editing_service)
await system.initialize()

# Generate mockup
result = await system.generate_product_mockup(
    base_image_bytes=image_data,
    prompt="Gaming artwork for playmat",
    user_name="player123",
    user_id=12345,
    aspect_ratio="16:9",
    category="playmat"
)
```

### Batch Generation
```python
requests = [
    {
        "base_image_bytes": image1,
        "prompt": "Playmat design",
        "user_name": "user1",
        "user_id": 1,
        "aspect_ratio": "16:9",
        "category": "playmat"
    },
    {
        "base_image_bytes": image2,
        "prompt": "T-shirt design",
        "user_name": "user2",
        "user_id": 2,
        "aspect_ratio": "1:1",
        "category": "shirt"
    }
]

results = await system.generate_multiple_mockups(requests)
```

### System Status
```python
# Health check
health = await system.health_check()

# System status
status = await system.get_system_status()

# Architecture info
info = system.get_architecture_info()
```

## Migration Guide

### From Legacy System
The new system provides backward compatibility through adapter layers:

```python
# Old way (still works)
from services.specialized_generators import GeneratorFactory

# New way (recommended)
from services.mockup_system_v2 import MockupSystemV2
```

### Integration Points
1. **Bot Integration**: `services/image_orchestration_service.py`
2. **WooCommerce Integration**: Through existing product sync queues
3. **Legacy Mockup Service**: Gradual replacement via adapters

## Benefits

### Maintainability
- Clear separation of concerns
- Easy to understand and modify
- Comprehensive testing capabilities
- Detailed error handling and logging

### Extensibility
- Add new product types by creating new generators
- Extend processing through new processors
- Add new strategies through strategy pattern
- Plugin-like architecture for generators

### Performance
- Concurrent job processing
- Priority-based queue management
- Efficient generator selection
- Resource usage optimization

### Reliability
- Comprehensive validation at all levels
- Graceful error handling and recovery
- Retry logic for failed operations
- Health monitoring and metrics

## Testing

### Unit Tests
Each component can be tested in isolation:
```python
from services.mockup.validators import MockupValidator

validator = MockupValidator()
errors = validator.validate_context(mock_context)
```

### Integration Tests
```python
from services.mockup_system_v2 import validate_mockup_system

validation = await validate_mockup_system(editing_service)
```

### Health Checks
```python
system = MockupSystemV2(editing_service)
health = await system.health_check()
```

## Monitoring

### Metrics Available
- Generation success/failure rates
- Processing times per generator
- Queue sizes and wait times
- Resource utilization
- Error rates and types

### Logging
- Structured logging throughout
- Clear error messages
- Performance metrics
- Debug information for troubleshooting

## Future Enhancements

### Planned Features
1. **Advanced Caching**: Result caching for repeated requests
2. **A/B Testing**: Compare different generation strategies
3. **ML Optimization**: Machine learning for better generator selection
4. **Real-time Monitoring**: Live dashboard for system status
5. **Auto-scaling**: Dynamic resource allocation based on load

### Extension Points
1. **New Product Types**: Add generators for new categories
2. **Processing Pipelines**: Add new image processing steps
3. **Quality Metrics**: Implement quality scoring for results
4. **User Preferences**: Personal mockup style preferences
5. **Template System**: Pre-defined mockup templates

This architecture provides a solid foundation for current needs while enabling future growth and enhancement.