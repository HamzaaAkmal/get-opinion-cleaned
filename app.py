#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GetOpinion Application Entry Point - Simple Version
"""

if __name__ == '__main__':
    print("🚀 Starting GetOpinion via app.py...")
    
    # Simply import and run main
    try:
        from main import main
        print("✅ Imported main successfully")
        main()
    except ImportError as e:
        print(f"❌ Import error: {e}")
    except Exception as e:
        print(f"❌ Runtime error: {e}")
        import traceback
        traceback.print_exc()