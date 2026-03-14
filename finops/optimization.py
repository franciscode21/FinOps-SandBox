"""
Optimization Engine for FinOps
Generates recommendations for cost optimization
"""

from typing import Dict, List, Optional
from datetime import datetime
from .models import Recommendation


class OptimizationEngine:
    """Generates cost optimization recommendations"""

    def __init__(self):
        self.recommendations: Dict[str, List[Recommendation]] = {}
        self._counter = 0

    def _generate_id(self) -> str:
        """Generate unique ID"""
        rec_id = f"rec_{self._counter}"
        self._counter += 1
        return rec_id

    def create_recommendation(
        self,
        resource_id: str,
        title: str,
        description: str,
        estimated_savings: float,
        priority: str = "medium",
        action: str = "",
    ) -> Recommendation:
        """Create a cost optimization recommendation"""
        rec = Recommendation(
            id=self._generate_id(),
            resource_id=resource_id,
            title=title,
            description=description,
            estimated_savings=estimated_savings,
            priority=priority,
            action=action,
        )

        if resource_id not in self.recommendations:
            self.recommendations[resource_id] = []

        self.recommendations[resource_id].append(rec)
        return rec

    def get_recommendations(
        self, resource_id: Optional[str] = None, priority: Optional[str] = None
    ) -> List[Recommendation]:
        """Get recommendations"""
        recommendations = []

        if resource_id:
            recommendations = self.recommendations.get(resource_id, [])
        else:
            for recs in self.recommendations.values():
                recommendations.extend(recs)

        if priority:
            recommendations = [r for r in recommendations if r.priority == priority]

        return sorted(
            recommendations, key=lambda r: r.estimated_savings, reverse=True
        )

    def analyze_idle_resources(
        self, resources: List, metrics: Dict, usage_threshold: float = 0.1
    ) -> List[Recommendation]:
        """Analyze and recommend idle resource termination"""
        recommendations = []

        for resource in resources:
            resource_metrics = metrics.get(resource.id, {})

            if not resource_metrics:
                continue

            # Check if resource usage is consistently low
            avg_usage = resource_metrics.get("avg_usage", 100)

            if avg_usage < (usage_threshold * 100):
                rec = self.create_recommendation(
                    resource_id=resource.id,
                    title="Terminate Idle Resource",
                    description=f"Resource {resource.name} shows low usage ({avg_usage:.2f}%). "
                    "Consider terminating to reduce costs.",
                    estimated_savings=resource_metrics.get("monthly_cost", 0),
                    priority="high",
                    action=f"Terminate resource {resource.id}",
                )
                recommendations.append(rec)

        return recommendations

    def analyze_overprovisioning(
        self, resources: List, metrics: Dict, threshold_percent: float = 70
    ) -> List[Recommendation]:
        """Analyze and recommend right-sizing of overprovisioned resources"""
        recommendations = []

        for resource in resources:
            resource_metrics = metrics.get(resource.id, {})

            if not resource_metrics:
                continue

            size = resource_metrics.get("current_size")
            recommended_size = resource_metrics.get("recommended_size")

            if recommended_size and recommended_size < size:
                savings = resource_metrics.get("potential_savings", 0)

                if savings > 0:
                    rec = self.create_recommendation(
                        resource_id=resource.id,
                        title="Downsize Overprovisioned Resource",
                        description=f"Resource {resource.name} can be downsized from {size} to {recommended_size}. "
                        f"Estimated savings: ${savings:.2f}/month.",
                        estimated_savings=savings,
                        priority="medium",
                        action=f"Resize resource {resource.id} from {size} to {recommended_size}",
                    )
                    recommendations.append(rec)

        return recommendations

    def analyze_reserved_instances(
        self, resources: List, metrics: Dict
    ) -> List[Recommendation]:
        """Recommend Reserved Instances or Savings Plans"""
        recommendations = []

        for resource in resources:
            resource_metrics = metrics.get(resource.id, {})

            if not resource_metrics:
                continue

            uptime_percent = resource_metrics.get("uptime_percent", 0)
            monthly_cost = resource_metrics.get("monthly_cost", 0)

            # If resource runs > 70% of the time, recommend RI
            if uptime_percent > 70:
                savings = monthly_cost * 0.3  # Rough estimate: 30% savings
                rec = self.create_recommendation(
                    resource_id=resource.id,
                    title="Purchase Reserved Instance",
                    description=f"Resource {resource.name} runs {uptime_percent}% of the time. "
                    f"Purchasing a 1-year Reserved Instance could save ~${savings:.2f}/month.",
                    estimated_savings=savings * 12,  # Annual savings
                    priority="medium",
                    action=f"Purchase 1-year Reserved Instance for {resource.id}",
                )
                recommendations.append(rec)

        return recommendations

    def analyze_storage_optimization(
        self, resources: List, metrics: Dict
    ) -> List[Recommendation]:
        """Recommend storage optimization"""
        recommendations = []

        for resource in resources:
            resource_metrics = metrics.get(resource.id, {})

            if not resource_metrics:
                continue

            storage_type = resource_metrics.get("storage_type")
            utilization_percent = resource_metrics.get("utilization_percent", 0)
            monthly_cost = resource_metrics.get("monthly_cost", 0)

            # Recommend changing to cheaper storage tier if utilization is low
            if utilization_percent < 50 and storage_type != "cold":
                savings = monthly_cost * 0.4
                rec = self.create_recommendation(
                    resource_id=resource.id,
                    title="Move to Cold Storage",
                    description=f"Storage resource {resource.name} has low utilization ({utilization_percent}%). "
                    f"Moving to cold storage could save ~${savings:.2f}/month.",
                    estimated_savings=savings,
                    priority="low",
                    action=f"Migrate storage {resource.id} to cold tier",
                )
                recommendations.append(rec)

        return recommendations

    def get_total_savings(self, resource_id: Optional[str] = None) -> float:
        """Calculate total potential savings"""
        recommendations = self.get_recommendations(resource_id)
        return sum(r.estimated_savings for r in recommendations)

    def get_optimization_summary(self) -> Dict:
        """Get optimization summary"""
        all_recs = self.get_recommendations()

        by_priority = {"high": 0, "medium": 0, "low": 0}
        for rec in all_recs:
            if rec.priority in by_priority:
                by_priority[rec.priority] += 1

        return {
            "total_recommendations": len(all_recs),
            "by_priority": by_priority,
            "total_potential_savings": self.get_total_savings(),
            "resources_with_recommendations": len(self.recommendations),
        }

    def get_resource_optimization(self, resource_id: str) -> Dict:
        """Get optimization details for a specific resource"""
        recs = self.recommendations.get(resource_id, [])

        return {
            "resource_id": resource_id,
            "recommendation_count": len(recs),
            "recommendations": [
                {
                    "id": r.id,
                    "title": r.title,
                    "priority": r.priority,
                    "estimated_savings": r.estimated_savings,
                }
                for r in recs
            ],
            "total_savings": sum(r.estimated_savings for r in recs),
        }
