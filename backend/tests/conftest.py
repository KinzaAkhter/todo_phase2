import sys
import os
# Add the src directory to the path so tests can import from the backend
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# This file can be used to define fixtures and configuration for pytest
# that will be shared across all test files