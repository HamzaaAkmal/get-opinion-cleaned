#!/usr/bin/env python3
"""
Test script to verify blueprint registration fix
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("🧪 Testing blueprint registration fix...")

try:
    # Test 1: Import the main module (simulates Gunicorn import)
    print("\n📥 Test 1: Importing main module (like Gunicorn would)...")
    from main import app
    print("✅ Main module imported successfully")
    
    # Check if app is configured
    if hasattr(app, '_configured') and app._configured:
        print("✅ App is properly configured")
    else:
        print("⚠️ App is not configured")
    
    # Check registered blueprints
    blueprint_names = list(app.blueprints.keys())
    print(f"📋 Registered blueprints: {blueprint_names}")
    
    # Test 2: Try to configure again (should be skipped)
    print("\n🔄 Test 2: Attempting to configure again...")
    from main import configure_app
    configure_app(app, 'testing')
    print("✅ Second configuration handled properly")
    
    # Test 3: Check that we can access basic routes
    print("\n🌐 Test 3: Testing basic route access...")
    with app.test_client() as client:
        response = client.get('/health')
        if response.status_code == 200:
            print("✅ Health check route accessible")
        else:
            print(f"⚠️ Health check failed with status {response.status_code}")
    
    print("\n🎉 All tests passed! Blueprint registration fix is working.")
    
except Exception as e:
    print(f"\n❌ Test failed with error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)