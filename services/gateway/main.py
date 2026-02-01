"""
API Gateway - Main Entry Point

Central API gateway for the Super SOC platform.
Handles:
- Authentication and authorization
- Rate limiting
- Request routing
- API versioning
- Response caching
"""

from fastapi import FastAPI, Request, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from contextlib import asynccontextmanager
from typing import Optional
import time
import uuid

from shared.common.config import load_config, get_config
from shared.common.logging import get_logger, LogContext

# Initialize logger
logger = get_logger("gateway")

# Simplified auth for demo (full auth requires JWT keys)
class DemoUser:
    id = "demo-user"
    username = "demo"
    email = "demo@supersoc.local"

async def get_current_user():
    """Demo user - replace with real auth"""
    return DemoUser()

async def require_permission(permission):
    """Demo permission check"""
    async def checker():
        return DemoUser()
    return checker


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle management"""
    # Startup
    logger.info("Starting Super SOC API Gateway", version=app.version)
    
    # Load configuration
    try:
        load_config()
        config = get_config()
        logger.info("Configuration loaded", environment=config.environment.value)
    except Exception as e:
        logger.exception("Failed to load configuration")
        raise
    
    # Initialize connections
    # TODO: Initialize database connections, message queues, etc.
    
    yield
    
    # Shutdown
    logger.info("Shutting down API Gateway")
    # TODO: Close connections


# Create FastAPI app
app = FastAPI(
    title="Super SOC Platform API",
    description="Enterprise-grade autonomous security operations platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on environment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Configure based on environment
)


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Add request ID to all requests"""
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    with LogContext(request_id=request_id):
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    start_time = time.time()
    
    logger.info(
        f"Request started: {request.method} {request.url.path}",
        method=request.method,
        path=request.url.path,
        client_ip=request.client.host if request.client else None
    )
    
    try:
        response = await call_next(request)
        
        duration_ms = (time.time() - start_time) * 1000
        
        logger.info(
            f"Request completed: {request.method} {request.url.path}",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms
        )
        
        response.headers["X-Process-Time"] = f"{duration_ms:.2f}ms"
        
        return response
    
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.exception(
            f"Request failed: {request.method} {request.url.path}",
            duration_ms=duration_ms
        )
        raise


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.status_code,
                "message": exc.detail,
                "request_id": getattr(request.state, "request_id", None)
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.exception("Unhandled exception")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": 500,
                "message": "Internal server error",
                "request_id": getattr(request.state, "request_id", None)
            }
        }
    )


# ==================== Routes ====================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Super SOC Platform",
        "version": "1.0.0",
        "status": "operational",
        "documentation": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    # TODO: Check database, message queue, etc.
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "components": {
            "api": "healthy",
            "database": "healthy",
            "message_queue": "healthy",
            "cache": "healthy"
        }
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    # TODO: Implement actual metrics
    return {
        "requests_total": 0,
        "requests_success": 0,
        "requests_failed": 0,
        "avg_response_time_ms": 0
    }


# ==================== Events API ====================

@app.post("/api/v1/events")
async def ingest_event(
    event: dict,
    user = Depends(get_current_user)
):
    """
    Ingest security event
    
    Permissions: EVENT_WRITE
    """
    logger.info("Event ingested", event_type=event.get("type"))
    
    # TODO: Send to Kafka topic
    # TODO: Return event ID
    
    return {
        "id": str(uuid.uuid4()),
        "status": "accepted",
        "message": "Event queued for processing"
    }


@app.get("/api/v1/events/{event_id}")
async def get_event(
    event_id: str,
    user = Depends(get_current_user)
):
    """
    Get event by ID
    
    Permissions: EVENT_READ
    """
    # TODO: Query from database
    raise HTTPException(status_code=404, detail="Event not found")


@app.get("/api/v1/events")
async def query_events(
    query: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    Query events
    
    Permissions: EVENT_READ
    """
    logger.info("Events queried", query=query, limit=limit)
    
    # TODO: Query from ClickHouse/OpenSearch
    
    return {
        "events": [],
        "total": 0,
        "query": query
    }


# ==================== Alerts API ====================

@app.get("/api/v1/alerts")
async def list_alerts(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    List alerts
    
    Permissions: ALERT_READ
    """
    logger.info("Alerts listed", status=status, severity=severity)
    
    # TODO: Query from database
    
    return {
        "alerts": [],
        "total": 0
    }


@app.get("/api/v1/alerts/{alert_id}")
async def get_alert(
    alert_id: str,
    user = Depends(get_current_user)
):
    """
    Get alert by ID
    
    Permissions: ALERT_READ
    """
    # TODO: Query from database
    raise HTTPException(status_code=404, detail="Alert not found")


@app.put("/api/v1/alerts/{alert_id}")
async def update_alert(
    alert_id: str,
    alert_update: dict,
    user = Depends(get_current_user)
):
    """
    Update alert
    
    Permissions: ALERT_WRITE
    """
    logger.info("Alert updated", alert_id=alert_id)
    
    # TODO: Update in database
    
    return {
        "id": alert_id,
        "status": "updated"
    }


# ==================== Incidents API ====================

@app.get("/api/v1/incidents")
async def list_incidents(
    status: Optional[str] = None,
    assigned_to: Optional[str] = None,
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    List incidents
    
    Permissions: INCIDENT_READ
    """
    logger.info("Incidents listed")
    
    # TODO: Query from database
    
    return {
        "incidents": [],
        "total": 0
    }


@app.post("/api/v1/incidents")
async def create_incident(
    incident: dict,
    user = Depends(get_current_user)
):
    """
    Create incident
    
    Permissions: INCIDENT_WRITE
    """
    logger.info("Incident created")
    
    # TODO: Create in database
    
    return {
        "id": str(uuid.uuid4()),
        "status": "created"
    }


@app.get("/api/v1/incidents/{incident_id}")
async def get_incident(
    incident_id: str,
    user = Depends(get_current_user)
):
    """
    Get incident by ID
    
    Permissions: INCIDENT_READ
    """
    # TODO: Query from database
    raise HTTPException(status_code=404, detail="Incident not found")


# ==================== Threat Intelligence API ====================

@app.get("/api/v1/threat-intel/iocs")
async def list_iocs(
    ioc_type: Optional[str] = None,
    active: bool = True,
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    List IOCs
    
    Permissions: THREAT_INTEL_READ
    """
    logger.info("IOCs listed", ioc_type=ioc_type)
    
    # TODO: Query from database
    
    return {
        "iocs": [],
        "total": 0
    }


@app.post("/api/v1/threat-intel/iocs")
async def add_ioc(
    ioc: dict,
    user = Depends(get_current_user)
):
    """
    Add IOC
    
    Permissions: THREAT_INTEL_WRITE
    """
    logger.info("IOC added", ioc_type=ioc.get("type"))
    
    # TODO: Store in database
    
    return {
        "id": str(uuid.uuid4()),
        "status": "added"
    }


@app.post("/api/v1/threat-intel/check")
async def check_ioc(
    value: str,
    user = Depends(get_current_user)
):
    """
    Check if value is a known IOC
    
    Permissions: THREAT_INTEL_READ
    """
    logger.info("IOC checked", value=value)
    
    # TODO: Check against IOC database
    
    return {
        "value": value,
        "is_malicious": False,
        "confidence": 0.0,
        "sources": []
    }


# ==================== Playbooks API ====================

@app.get("/api/v1/playbooks")
async def list_playbooks(
    user = Depends(get_current_user)
):
    """
    List playbooks
    
    Permissions: PLAYBOOK_READ
    """
    logger.info("Playbooks listed")
    
    # TODO: Query from database
    
    return {
        "playbooks": [],
        "total": 0
    }


@app.post("/api/v1/playbooks/{playbook_id}/execute")
async def execute_playbook(
    playbook_id: str,
    inputs: dict,
    user = Depends(get_current_user)
):
    """
    Execute playbook
    
    Permissions: PLAYBOOK_EXECUTE
    """
    logger.info("Playbook execution requested", playbook_id=playbook_id)
    
    # TODO: Queue playbook execution
    
    return {
        "execution_id": str(uuid.uuid4()),
        "status": "queued",
        "playbook_id": playbook_id
    }


# ==================== AI API ====================

@app.post("/api/v1/ai/query")
async def ai_query(
    query: dict,
    user = Depends(get_current_user)
):
    """
    Natural language query to AI
    
    Permissions: AI_QUERY
    """
    logger.info("AI query received", query=query.get("question"))
    
    # TODO: Forward to AI service
    
    return {
        "answer": "AI query processing...",
        "confidence": 0.9,
        "sources": []
    }


@app.get("/api/v1/ai/decisions")
async def list_ai_decisions(
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    List AI decisions
    """
    logger.info("AI decisions listed")
    
    # TODO: Query from database
    
    return {
        "decisions": [],
        "total": 0
    }


@app.get("/api/v1/ai/decisions/{decision_id}")
async def get_ai_decision(
    decision_id: str,
    user = Depends(get_current_user)
):
    """
    Get AI decision details with explanation
    """
    # TODO: Query from database
    raise HTTPException(status_code=404, detail="Decision not found")


@app.post("/api/v1/ai/decisions/{decision_id}/approve")
async def approve_ai_decision(
    decision_id: str,
    user = Depends(get_current_user)
):
    """
    Approve AI decision for execution
    
    Permissions: PLAYBOOK_APPROVE
    """
    logger.info("AI decision approved", decision_id=decision_id, user_id=user.id)
    
    # TODO: Trigger execution
    
    return {
        "decision_id": decision_id,
        "status": "approved",
        "execution_status": "pending"
    }


# ==================== User Management API ====================

@app.get("/api/v1/users/me")
async def get_current_user_info(user = Depends(get_current_user)):
    """Get current user information"""
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "roles": [r.value for r in user.roles],
        "permissions": [p.value for p in user.get_all_permissions()]
    }


@app.get("/api/v1/users")
async def list_users(
    user = Depends(get_current_user)
):
    """
    List users
    
    Permissions: USER_READ
    """
    # TODO: Query from database
    return {
        "users": [],
        "total": 0
    }


# ==================== System Admin API ====================

@app.get("/api/v1/system/status")
async def system_status(
    user = Depends(get_current_user)
):
    """
    Get system status
    
    Permissions: SYSTEM_ADMIN
    """
    # TODO: Gather system metrics
    return {
        "status": "operational",
        "services": {},
        "metrics": {}
    }


@app.get("/api/v1/system/audit")
async def system_audit(
    limit: int = 100,
    user = Depends(get_current_user)
):
    """
    Get audit logs
    
    Permissions: SYSTEM_AUDIT
    """
    # TODO: Query audit logs
    return {
        "audit_logs": [],
        "total": 0
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
