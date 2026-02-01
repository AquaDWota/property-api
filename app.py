"""
Property Investment API - Production Version for Render
Serves property data from JSON file with full CRUD operations
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

# Data file path
DATA_FILE = "properties_data.json"


def load_properties():
    """Load properties from JSON file"""
    if not os.path.exists(DATA_FILE):
        return []
    
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading properties: {e}")
        return []


def save_properties(properties):
    """Save properties to JSON file"""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(properties, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving properties: {e}")
        return False


# Initialize with sample data if file doesn't exist
def initialize_data():
    """Create sample data on first run"""
    if not os.path.exists(DATA_FILE):
        sample_data = [
            {
                "id": "prop_001",
                "address": "123 Main St",
                "city": "Hartford",
                "state": "CT",
                "zipCode": "06103",
                "listPrice": 250000,
                "estimatedRent": 2000,
                "bedrooms": 3,
                "bathrooms": 2,
                "sqft": 1500,
                "yearBuilt": 2005,
                "propertyTaxPerYear": 5000,
                "insurancePerYear": 1200,
                "hoaFees": 0,
                "propertyType": "single_family"
            },
            {
                "id": "prop_002",
                "address": "456 Oak Ave",
                "city": "Hartford",
                "state": "CT",
                "zipCode": "06103",
                "listPrice": 180000,
                "estimatedRent": 1600,
                "bedrooms": 2,
                "bathrooms": 1,
                "sqft": 1100,
                "yearBuilt": 1995,
                "propertyTaxPerYear": 3800,
                "insurancePerYear": 950,
                "hoaFees": 250,
                "propertyType": "condo"
            },
            {
                "id": "prop_003",
                "address": "789 Elm Street",
                "city": "Hartford",
                "state": "CT",
                "zipCode": "06103",
                "listPrice": 420000,
                "estimatedRent": 3200,
                "bedrooms": 6,
                "bathrooms": 4,
                "sqft": 2800,
                "yearBuilt": 2010,
                "propertyTaxPerYear": 8500,
                "insurancePerYear": 2100,
                "hoaFees": 0,
                "units": 2,
                "propertyType": "multi_family"
            },
            {
                "id": "prop_004",
                "address": "321 Pine Ln",
                "city": "Hartford",
                "state": "CT",
                "zipCode": "06103",
                "listPrice": 310000,
                "estimatedRent": 2400,
                "bedrooms": 3,
                "bathrooms": 2.5,
                "sqft": 1800,
                "yearBuilt": 2015,
                "propertyTaxPerYear": 6200,
                "insurancePerYear": 1400,
                "hoaFees": 150,
                "propertyType": "townhouse"
            }
        ]
        save_properties(sample_data)
        print("✅ Initialized with sample property data")


# Initialize on startup
initialize_data()


# ----------------------------
# API Routes
# ----------------------------

@app.route('/')
def home():
    """API documentation"""
    return jsonify({
        "name": "Property Investment API",
        "version": "1.0",
        "description": "REST API for real estate investment property data",
        "endpoints": {
            "GET /": "This documentation",
            "GET /health": "Health check",
            "GET /api/properties": "Get all properties (supports filters)",
            "GET /api/properties/<id>": "Get property by ID",
            "GET /api/properties/zipcode/<zip>": "Get properties by zip code",
            "POST /api/properties": "Add new property",
            "PUT /api/properties/<id>": "Update property",
            "DELETE /api/properties/<id>": "Delete property",
            "POST /api/analyze": "Get formatted data for Estate.AI analysis"
        },
        "filters": {
            "zipCode": "Filter by zip code",
            "propertyType": "Filter by type (single_family, multi_family, condo, townhouse)",
            "minPrice": "Minimum list price",
            "maxPrice": "Maximum list price"
        },
        "example": "GET /api/properties?zipCode=06103&propertyType=condo&maxPrice=200000"
    })


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "property-api"})


@app.route('/api/properties', methods=['GET'])
def get_all_properties():
    """Get all properties with optional filtering"""
    properties = load_properties()
    
    # Get query parameters
    zip_code = request.args.get('zipCode')
    property_type = request.args.get('propertyType')
    min_price = request.args.get('minPrice', type=float)
    max_price = request.args.get('maxPrice', type=float)
    
    # Apply filters
    filtered = properties
    
    if zip_code:
        filtered = [p for p in filtered if p.get('zipCode') == zip_code]
    
    if property_type:
        filtered = [p for p in filtered if p.get('propertyType') == property_type]
    
    if min_price is not None:
        filtered = [p for p in filtered if p.get('listPrice', 0) >= min_price]
    
    if max_price is not None:
        filtered = [p for p in filtered if p.get('listPrice', 0) <= max_price]
    
    return jsonify({
        "total": len(filtered),
        "properties": filtered
    })


@app.route('/api/properties/<property_id>', methods=['GET'])
def get_property(property_id):
    """Get a specific property by ID"""
    properties = load_properties()
    property_data = next((p for p in properties if p.get('id') == property_id), None)
    
    if property_data:
        return jsonify(property_data)
    else:
        return jsonify({"error": "Property not found"}), 404


@app.route('/api/properties/zipcode/<zip_code>', methods=['GET'])
def get_by_zipcode(zip_code):
    """Get all properties in a specific zip code"""
    properties = load_properties()
    filtered = [p for p in properties if p.get('zipCode') == zip_code]
    
    return jsonify({
        "zipCode": zip_code,
        "total": len(filtered),
        "properties": filtered
    })


@app.route('/api/properties', methods=['POST'])
def add_property():
    """Add a new property"""
    properties = load_properties()
    new_property = request.json
    
    # Validate required fields
    required_fields = ['id', 'address', 'zipCode', 'listPrice', 'estimatedRent']
    missing = [f for f in required_fields if f not in new_property]
    
    if missing:
        return jsonify({"error": f"Missing required fields: {missing}"}), 400
    
    # Check if ID already exists
    if any(p.get('id') == new_property['id'] for p in properties):
        return jsonify({"error": "Property ID already exists"}), 400
    
    properties.append(new_property)
    
    if save_properties(properties):
        return jsonify({"message": "Property added successfully", "property": new_property}), 201
    else:
        return jsonify({"error": "Failed to save property"}), 500


@app.route('/api/properties/<property_id>', methods=['PUT'])
def update_property(property_id):
    """Update an existing property"""
    properties = load_properties()
    updated_data = request.json
    
    for i, p in enumerate(properties):
        if p.get('id') == property_id:
            # Merge updates with existing data
            properties[i] = {**p, **updated_data}
            
            if save_properties(properties):
                return jsonify({"message": "Property updated", "property": properties[i]})
            else:
                return jsonify({"error": "Failed to save property"}), 500
    
    return jsonify({"error": "Property not found"}), 404


@app.route('/api/properties/<property_id>', methods=['DELETE'])
def delete_property(property_id):
    """Delete a property"""
    properties = load_properties()
    filtered = [p for p in properties if p.get('id') != property_id]
    
    if len(filtered) == len(properties):
        return jsonify({"error": "Property not found"}), 404
    
    if save_properties(filtered):
        return jsonify({"message": "Property deleted successfully"})
    else:
        return jsonify({"error": "Failed to delete property"}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze_properties():
    """
    Get properties formatted for Estate.AI agent analysis
    
    Request body examples:
    - {"zipCode": "06103"}
    - {"propertyIds": ["prop_001", "prop_002"]}
    - {"query": "Find best ROI properties", "zipCode": "06103"}
    """
    request_data = request.json or {}
    properties = load_properties()
    
    # Filter based on request
    if 'zipCode' in request_data:
        filtered = [p for p in properties if p.get('zipCode') == request_data['zipCode']]
    elif 'propertyIds' in request_data:
        filtered = [p for p in properties if p.get('id') in request_data['propertyIds']]
    else:
        filtered = properties
    
    # Return in Estate.AI format
    return jsonify({
        "query": request_data.get("query", "Analyze these investment properties"),
        "properties": filtered
    })


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # For local development
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
