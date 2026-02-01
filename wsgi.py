"""
WSGI Application Entry Point for Apache
Serves the FastAPI backend through Apache with mod_wsgi
"""
import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set environment variables
os.environ.setdefault('ENVIRONMENT', 'production')

# Import FastAPI application
from services.gateway.main import app as application

# For debugging
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(application, host="0.0.0.0", port=8000)
