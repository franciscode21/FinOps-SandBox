"""
Resource Manager for FinOps
Handles CRUD operations for cloud resources
"""

from typing import Dict, List, Optional
from datetime import datetime
from .models import CloudResource, ResourceType, CloudProvider, CostData, UsageMetric
import json


class ResourceManager:
    """Manages cloud resources with CRUD operations"""

    def __init__(self):
        self.resources: Dict[str, CloudResource] = {}
        self.cost_data: Dict[str, List[CostData]] = {}
        self.usage_metrics: Dict[str, List[UsageMetric]] = {}

    def create_resource(
        self,
        id: str,
        name: str,
        resource_type: ResourceType,
        provider: CloudProvider,
        region: str,
        tags: Dict[str, str] = None,
        metadata: Dict = None,
    ) -> CloudResource:
        """Create a new cloud resource"""
        if id in self.resources:
            raise ValueError(f"Resource with ID {id} already exists")

        resource = CloudResource(
            id=id,
            name=name,
            type=resource_type,
            provider=provider,
            region=region,
            tags=tags or {},
            metadata=metadata or {},
        )
        self.resources[id] = resource
        self.cost_data[id] = []
        self.usage_metrics[id] = []
        return resource

    def read_resource(self, resource_id: str) -> Optional[CloudResource]:
        """Retrieve a resource by ID"""
        return self.resources.get(resource_id)

    def list_resources(
        self,
        provider: Optional[CloudProvider] = None,
        resource_type: Optional[ResourceType] = None,
        region: Optional[str] = None,
    ) -> List[CloudResource]:
        """List resources with optional filters"""
        resources = list(self.resources.values())

        if provider:
            resources = [r for r in resources if r.provider == provider]
        if resource_type:
            resources = [r for r in resources if r.type == resource_type]
        if region:
            resources = [r for r in resources if r.region == region]

        return resources

    def update_resource(
        self,
        resource_id: str,
        name: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict] = None,
        status: Optional[str] = None,
    ) -> Optional[CloudResource]:
        """Update a resource"""
        resource = self.resources.get(resource_id)
        if not resource:
            raise ValueError(f"Resource {resource_id} not found")

        if name:
            resource.name = name
        if tags is not None:
            resource.tags.update(tags)
        if metadata is not None:
            resource.metadata.update(metadata)
        if status:
            resource.status = status

        return resource

    def delete_resource(self, resource_id: str) -> bool:
        """Delete a resource"""
        if resource_id not in self.resources:
            raise ValueError(f"Resource {resource_id} not found")

        del self.resources[resource_id]
        del self.cost_data[resource_id]
        del self.usage_metrics[resource_id]
        return True

    def record_cost(self, resource_id: str, cost_data: CostData) -> CostData:
        """Record cost data for a resource"""
        if resource_id not in self.resources:
            raise ValueError(f"Resource {resource_id} not found")

        self.cost_data[resource_id].append(cost_data)
        return cost_data

    def record_usage(self, resource_id: str, metric: UsageMetric) -> UsageMetric:
        """Record usage metrics for a resource"""
        if resource_id not in self.resources:
            raise ValueError(f"Resource {resource_id} not found")

        self.usage_metrics[resource_id].append(metric)
        return metric

    def get_resource_costs(
        self, resource_id: str, days: int = 30
    ) -> List[CostData]:
        """Get cost history for a resource"""
        if resource_id not in self.cost_data:
            return []

        costs = self.cost_data[resource_id]
        cutoff_date = datetime.now().timestamp() - (days * 86400)

        return [c for c in costs if c.date.timestamp() >= cutoff_date]

    def get_resource_usage(
        self, resource_id: str, metric_name: str = None, days: int = 30
    ) -> List[UsageMetric]:
        """Get usage metrics for a resource"""
        if resource_id not in self.usage_metrics:
            return []

        metrics = self.usage_metrics[resource_id]
        cutoff_date = datetime.now().timestamp() - (days * 86400)

        filtered = [m for m in metrics if m.timestamp.timestamp() >= cutoff_date]

        if metric_name:
            filtered = [m for m in filtered if m.metric_name == metric_name]

        return filtered

    def get_all_resources_summary(self) -> Dict:
        """Get summary of all resources"""
        return {
            "total_resources": len(self.resources),
            "by_provider": self._count_by("provider"),
            "by_type": self._count_by("type"),
            "by_region": self._count_by("region"),
        }

    def _count_by(self, attribute: str) -> Dict[str, int]:
        """Count resources by attribute"""
        counts = {}
        for resource in self.resources.values():
            key = str(getattr(resource, attribute))
            counts[key] = counts.get(key, 0) + 1
        return counts
