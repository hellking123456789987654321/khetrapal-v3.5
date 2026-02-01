"""
Shared Data Models

Common data models used across all services.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from uuid import UUID, uuid4


class Severity(str, Enum):
    """Severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Status(str, Enum):
    """Generic status"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    FALSE_POSITIVE = "false_positive"


class AlertStatus(str, Enum):
    """Alert status"""
    NEW = "new"
    INVESTIGATING = "investigating"
    CONFIRMED = "confirmed"
    FALSE_POSITIVE = "false_positive"
    RESOLVED = "resolved"


class IncidentStatus(str, Enum):
    """Incident status"""
    NEW = "new"
    INVESTIGATING = "investigating"
    CONTAINED = "contained"
    ERADICATED = "eradicated"
    RECOVERED = "recovered"
    CLOSED = "closed"


class MITRETactic(str, Enum):
    """MITRE ATT&CK Tactics"""
    RECONNAISSANCE = "TA0043"
    RESOURCE_DEVELOPMENT = "TA0042"
    INITIAL_ACCESS = "TA0001"
    EXECUTION = "TA0002"
    PERSISTENCE = "TA0003"
    PRIVILEGE_ESCALATION = "TA0004"
    DEFENSE_EVASION = "TA0005"
    CREDENTIAL_ACCESS = "TA0006"
    DISCOVERY = "TA0007"
    LATERAL_MOVEMENT = "TA0008"
    COLLECTION = "TA0009"
    COMMAND_AND_CONTROL = "TA0011"
    EXFILTRATION = "TA0010"
    IMPACT = "TA0040"


class EventSource(str, Enum):
    """Event source types"""
    ENDPOINT = "endpoint"
    NETWORK = "network"
    FIREWALL = "firewall"
    IDS = "ids"
    WAF = "waf"
    PROXY = "proxy"
    CLOUD = "cloud"
    APPLICATION = "application"
    AUTHENTICATION = "authentication"
    EMAIL = "email"


class IOCType(str, Enum):
    """Indicator of Compromise types"""
    IP_ADDRESS = "ip_address"
    DOMAIN = "domain"
    URL = "url"
    EMAIL = "email"
    HASH_MD5 = "hash_md5"
    HASH_SHA1 = "hash_sha1"
    HASH_SHA256 = "hash_sha256"
    FILE_PATH = "file_path"
    REGISTRY_KEY = "registry_key"
    MUTEX = "mutex"
    USER_AGENT = "user_agent"
    CVE = "cve"


class BaseEvent(BaseModel):
    """Base security event model"""
    id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: EventSource
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None
    source_host: Optional[str] = None
    destination_host: Optional[str] = None
    user: Optional[str] = None
    process: Optional[str] = None
    command_line: Optional[str] = None
    raw_event: Dict[str, Any] = Field(default_factory=dict)
    normalized_event: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class Alert(BaseModel):
    """Alert model"""
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str
    severity: Severity
    status: AlertStatus = AlertStatus.NEW
    source: EventSource
    event_ids: List[UUID] = Field(default_factory=list)
    mitre_tactics: List[MITRETactic] = Field(default_factory=list)
    mitre_techniques: List[str] = Field(default_factory=list)
    iocs: List[str] = Field(default_factory=list)
    affected_assets: List[str] = Field(default_factory=list)
    assigned_to: Optional[str] = None
    incident_id: Optional[UUID] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    ai_analysis: Optional[Dict[str, Any]] = None
    confidence_score: Optional[float] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class Incident(BaseModel):
    """Incident model"""
    id: UUID = Field(default_factory=uuid4)
    title: str
    description: str
    severity: Severity
    status: IncidentStatus = IncidentStatus.NEW
    alert_ids: List[UUID] = Field(default_factory=list)
    affected_systems: List[str] = Field(default_factory=list)
    affected_users: List[str] = Field(default_factory=list)
    attack_vector: Optional[str] = None
    root_cause: Optional[str] = None
    assigned_to: Optional[str] = None
    team: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    resolved_at: Optional[datetime] = None
    response_actions: List[str] = Field(default_factory=list)
    timeline: List[Dict[str, Any]] = Field(default_factory=list)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class IOC(BaseModel):
    """Indicator of Compromise model"""
    id: UUID = Field(default_factory=uuid4)
    type: IOCType
    value: str
    confidence: float = Field(ge=0.0, le=1.0)
    severity: Severity
    source: str
    tags: List[str] = Field(default_factory=list)
    first_seen: datetime = Field(default_factory=datetime.utcnow)
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    expiration: Optional[datetime] = None
    is_active: bool = True
    description: Optional[str] = None
    related_campaigns: List[str] = Field(default_factory=list)
    mitre_techniques: List[str] = Field(default_factory=list)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class Asset(BaseModel):
    """Asset model"""
    id: UUID = Field(default_factory=uuid4)
    hostname: str
    ip_addresses: List[str] = Field(default_factory=list)
    mac_addresses: List[str] = Field(default_factory=list)
    asset_type: str  # server, workstation, network_device, etc.
    os: Optional[str] = None
    os_version: Optional[str] = None
    owner: Optional[str] = None
    business_unit: Optional[str] = None
    criticality: Severity = Severity.MEDIUM
    location: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    last_seen: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class PlaybookExecution(BaseModel):
    """Playbook execution model"""
    id: UUID = Field(default_factory=uuid4)
    playbook_id: UUID
    playbook_name: str
    trigger_type: str
    trigger_data: Dict[str, Any] = Field(default_factory=dict)
    status: str  # pending, running, completed, failed, cancelled
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    executed_by: str  # user_id or "system"
    steps_completed: int = 0
    steps_total: int = 0
    current_step: Optional[str] = None
    results: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }


class AIDecision(BaseModel):
    """AI decision model"""
    id: UUID = Field(default_factory=uuid4)
    agent_type: str  # observer, analyst, decision, executor, audit
    decision_type: str  # detection, correlation, response, etc.
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    alternatives: List[Dict[str, Any]] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    executed: bool = False
    execution_result: Optional[Dict[str, Any]] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v)
        }
