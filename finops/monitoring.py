"""
Monitoring System for FinOps
Tracks resource usage and performance metrics
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from .models import UsageMetric


class MonitoringSystem:
    """Monitors resource usage and collects metrics"""

    def __init__(self):
        self.metrics: Dict[str, List[UsageMetric]] = {}
        self.baselines: Dict[str, Dict] = {}

    def record_metric(
        self, resource_id: str, metric_name: str, value: float, unit: str = ""
    ) -> UsageMetric:
        """Record a usage metric"""
        metric = UsageMetric(
            resource_id=resource_id,
            metric_name=metric_name,
            value=value,
            unit=unit,
        )

        if resource_id not in self.metrics:
            self.metrics[resource_id] = []

        self.metrics[resource_id].append(metric)
        return metric

    def get_metrics(
        self,
        resource_id: str,
        metric_name: Optional[str] = None,
        hours: int = 24,
    ) -> List[UsageMetric]:
        """Get metrics for a resource"""
        if resource_id not in self.metrics:
            return []

        cutoff_time = datetime.now() - timedelta(hours=hours)
        metrics = self.metrics[resource_id]

        result = [m for m in metrics if m.timestamp >= cutoff_time]

        if metric_name:
            result = [m for m in result if m.metric_name == metric_name]

        return result

    def get_metric_statistics(
        self, resource_id: str, metric_name: str, hours: int = 24
    ) -> Dict:
        """Calculate statistics for a metric"""
        metrics = self.get_metrics(resource_id, metric_name, hours)

        if not metrics:
            return {"error": "No metrics found"}

        values = [m.value for m in metrics]

        return {
            "metric_name": metric_name,
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "total": sum(values),
            "period_hours": hours,
        }

    def set_baseline(self, resource_id: str, metric_name: str, baseline_value: float):
        """Set a baseline value for anomaly detection"""
        if resource_id not in self.baselines:
            self.baselines[resource_id] = {}

        self.baselines[resource_id][metric_name] = baseline_value

    def detect_anomalies(
        self, resource_id: str, metric_name: str, threshold_percent: float = 20.0
    ) -> Dict:
        """Detect anomalies in metrics based on baseline"""
        baseline = (
            self.baselines.get(resource_id, {}).get(metric_name)
        )

        if baseline is None:
            return {
                "anomaly_detected": False,
                "reason": "No baseline set",
            }

        stats = self.get_metric_statistics(resource_id, metric_name)

        if "error" in stats:
            return {
                "anomaly_detected": False,
                "reason": "No recent metrics",
            }

        current_avg = stats["avg"]
        deviation_percent = abs((current_avg - baseline) / baseline * 100)

        anomaly_detected = deviation_percent > threshold_percent

        return {
            "anomaly_detected": anomaly_detected,
            "baseline": baseline,
            "current_average": current_avg,
            "deviation_percent": deviation_percent,
            "threshold_percent": threshold_percent,
            "statistics": stats,
        }

    def get_resource_summary(self, resource_id: str) -> Dict:
        """Get summary of all metrics for a resource"""
        if resource_id not in self.metrics:
            return {"resource_id": resource_id, "metrics": []}

        metrics = self.metrics[resource_id]
        metric_names = set(m.metric_name for m in metrics)

        summary = {
            "resource_id": resource_id,
            "total_observations": len(metrics),
            "metric_types": list(metric_names),
            "latest_observations": {},
        }

        for metric_name in metric_names:
            metric_values = [m for m in metrics if m.metric_name == metric_name]
            latest = metric_values[-1] if metric_values else None

            if latest:
                summary["latest_observations"][metric_name] = {
                    "value": latest.value,
                    "unit": latest.unit,
                    "timestamp": latest.timestamp.isoformat(),
                }

        return summary

    def get_health_status(self, resource_id: str) -> Dict:
        """Get health status of a resource based on metrics"""
        summary = self.get_resource_summary(resource_id)

        if not summary.get("metric_types"):
            return {
                "resource_id": resource_id,
                "status": "unknown",
                "reason": "No metrics collected",
            }

        # Analyze anomalies across all metrics
        anomalies = 0
        for metric_name in summary.get("metric_types", []):
            anomaly_check = self.detect_anomalies(resource_id, metric_name)
            if anomaly_check.get("anomaly_detected"):
                anomalies += 1

        if anomalies == 0:
            status = "healthy"
        elif anomalies < len(summary.get("metric_types", [])) / 2:
            status = "warning"
        else:
            status = "critical"

        return {
            "resource_id": resource_id,
            "status": status,
            "anomalies_detected": anomalies,
            "total_metrics": len(summary.get("metric_types", [])),
        }

    def clear_old_metrics(self, hours: int = 720):
        """Clear metrics older than specified hours (default: 30 days)"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        cleared_count = 0

        for resource_id in self.metrics:
            original_count = len(self.metrics[resource_id])
            self.metrics[resource_id] = [
                m for m in self.metrics[resource_id]
                if m.timestamp >= cutoff_time
            ]
            cleared_count += original_count - len(self.metrics[resource_id])

        return {"cleared_metrics": cleared_count}
