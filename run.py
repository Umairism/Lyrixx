#!/usr/bin/env python3
"""
Lyrixx Application Entry Point

This script serves as the main entry point for the Lyrixx application.
Run this file to start the application.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from lyrixx.main import main
    
    if __name__ == "__main__":
        sys.exit(main())
        
except ImportError as e:
    print(f"Error importing Lyrixx modules: {e}")
    print("Please ensure all dependencies are installed:")
    print("pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"Error starting Lyrixx: {e}")
    sys.exit(1)
