"""
Startup script for Super SOC API Gateway
"""
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Now import and run the main app
if __name__ == "__main__":
    import uvicorn
    from services.gateway.main import app
    
    print("=" * 60)
    print("🚀 Super SOC Platform - API Gateway")
    print("=" * 60)
    print(f"📍 Swagger UI: http://localhost:8000/docs")
    print(f"📍 ReDoc: http://localhost:8000/redoc")
    print(f"📍 Health Check: http://localhost:8000/health")
    print("=" * 60)
    print()
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
