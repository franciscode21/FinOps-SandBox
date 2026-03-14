"""
Alert System for FinOps
Manages alerts and notifications
"""

from typing import Dict, List, Optional, Callable
from datetime import datetime
from .models import Alert, AlertSeverity


class AlertSystem:
    """Manages system alerts and notifications"""

    def __init__(self):
        self.alerts: Dict[str, Alert] = {}
        self.rules: List[Dict] = []
        self.handlers: List[Callable] = []
        self._counter = 0

    def create_alert(
        self,
        title: str,
        message: str,
        severity: AlertSeverity,
        resource_id: Optional[str] = None,
    ) -> Alert:
        """Create and register a new alert"""
        alert_id = f"alert_{self._counter}"
        self._counter += 1

        alert = Alert(
            id=alert_id,
            title=title,
            message=message,
            severity=severity,
            resource_id=resource_id,
        )

        self.alerts[alert_id] = alert

        # Trigger handlers
        for handler in self.handlers:
            try:
                handler(alert)
            except Exception as e:
                print(f"Error in alert handler: {e}")

        return alert

    def get_alert(self, alert_id: str) -> Optional[Alert]:
        """Retrieve an alert by ID"""
        return self.alerts.get(alert_id)

    def list_alerts(
        self,
        severity: Optional[AlertSeverity] = None,
        acknowledged: Optional[bool] = None,
        resource_id: Optional[str] = None,
    ) -> List[Alert]:
        """List alerts with optional filters"""
        alerts = list(self.alerts.values())

        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        if acknowledged is not None:
            alerts = [a for a in alerts if a.acknowledged == acknowledged]
        if resource_id:
            alerts = [a for a in alerts if a.resource_id == resource_id]

        return sorted(alerts, key=lambda a: a.created_at, reverse=True)

    def acknowledge_alert(self, alert_id: str) -> Optional[Alert]:
        """Mark an alert as acknowledged"""
        alert = self.alerts.get(alert_id)
        if not alert:
            raise ValueError(f"Alert {alert_id} not found")

        alert.acknowledged = True
        return alert

    def delete_alert(self, alert_id: str) -> bool:
        """Delete an alert"""
        if alert_id not in self.alerts:
            raise ValueError(f"Alert {alert_id} not found")

        del self.alerts[alert_id]
        return True

    def create_rule(
        self, name: str, condition: Callable, alert_config: Dict
    ) -> Dict:
        """Create an alert rule"""
        rule = {
            "name": name,
            "condition": condition,
            "alert_config": alert_config,
            "enabled": True,
            "triggered_count": 0,
        }
        self.rules.append(rule)
        return rule

    def check_rules(self, context: Dict) -> List[Alert]:
        """Check all rules and create alerts if conditions are met"""
        triggered_alerts = []

        for rule in self.rules:
            if not rule["enabled"]:
                continue

            try:
                if rule["condition"](context):
                    alert = self.create_alert(
                        title=rule["alert_config"].get("title", "Alert"),
                        message=rule["alert_config"].get("message", ""),
                        severity=rule["alert_config"].get(
                            "severity", AlertSeverity.INFO
                        ),
                        resource_id=context.get("resource_id"),
                    )
                    rule["triggered_count"] += 1
                    triggered_alerts.append(alert)
            except Exception as e:
                print(f"Error checking rule {rule['name']}: {e}")

        return triggered_alerts

    def register_handler(self, handler: Callable):
        """Register a handler for alert events"""
        self.handlers.append(handler)

    def get_statistics(self) -> Dict:
        """Get alert statistics"""
        all_alerts = list(self.alerts.values())

        by_severity = {}
        for severity in AlertSeverity:
            count = sum(1 for a in all_alerts if a.severity == severity)
            by_severity[severity.value] = count

        unacknowledged = sum(1 for a in all_alerts if not a.acknowledged)

        return {
            "total_alerts": len(all_alerts),
            "by_severity": by_severity,
            "unacknowledged": unacknowledged,
            "active_rules": sum(1 for r in self.rules if r["enabled"]),
        }

    def clear_acknowledged_alerts(self, days: int = 7) -> int:
        """Clear acknowledged alerts older than specified days"""
        from datetime import timedelta

        cutoff_time = datetime.now() - timedelta(days=days)
        cleared = 0

        for alert_id in list(self.alerts.keys()):
            alert = self.alerts[alert_id]
            if alert.acknowledged and alert.created_at < cutoff_time:
                del self.alerts[alert_id]
                cleared += 1

        return cleared

    def bulk_acknowledge_resource_alerts(
        self, resource_id: str, severity: Optional[AlertSeverity] = None
    ) -> int:
        """Acknowledge all alerts for a resource"""
        acknowledged = 0

        for alert in self.alerts.values():
            if alert.resource_id == resource_id:
                if severity is None or alert.severity == severity:
                    alert.acknowledged = True
                    acknowledged += 1

        return acknowledged
