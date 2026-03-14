"""
Data models for FinOps resources
"""

from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any, List


class CloudProvider(Enum):
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"


class ResourceType(Enum):
    COMPUTE = "compute"
    STORAGE = "storage"
    DATABASE = "database"
    NETWORK = "network"
    ANALYTICS = "analytics"
    OTHER = "other"


class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class CloudResource:
    """Represents a cloud resource"""
    id: str
    name: str
    type: ResourceType
    provider: CloudProvider
    region: str
    created_at: datetime = field(default_factory=datetime.now)
    tags: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: str = "active"


@dataclass
class CostData:
    """Represents resource cost information"""
    resource_id: str
    daily_cost: float
    monthly_cost: float
    currency: str = "USD"
    date: datetime = field(default_factory=datetime.now)
    details: Dict[str, float] = field(default_factory=dict)


@dataclass
class UsageMetric:
    """Represents resource usage metrics"""
    resource_id: str
    metric_name: str
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)
    dimension: str = ""


@dataclass
class Budget:
    """Represents a cost budget"""
    id: str
    name: str
    monthly_limit: float
    spent_amount: float = 0.0
    currency: str = "USD"
    alert_threshold: float = 0.8
    resources: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Alert:
    """Represents a system alert"""
    id: str
    title: str
    message: str
    severity: AlertSeverity
    resource_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    acknowledged: bool = False


@dataclass
class Recommendation:
    """Represents an optimization recommendation"""
    id: str
    resource_id: str
    title: str
    description: str
    estimated_savings: float
    priority: str
    action: str
    created_at: datetime = field(default_factory=datetime.now)
