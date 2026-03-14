"""
Reporting System for FinOps
Generates comprehensive reports and exports
"""

from typing import Dict, List, Optional
from datetime import datetime
import json


class ReportGenerator:
    """Generates reports from FinOps data"""

    def __init__(self):
        self.report_history: List[Dict] = []

    def generate_cost_report(
        self,
        budget_manager,
        period_name: str = "current_month",
        detailed: bool = False,
    ) -> Dict:
        """Generate a comprehensive cost report"""
        all_budgets_status = budget_manager.get_all_budgets_status()

        report = {
            "report_type": "cost_report",
            "period": period_name,
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_budgets": len(all_budgets_status),
                "total_spent": sum(b["monthly_spent"] for b in all_budgets_status),
                "total_limit": sum(b["monthly_limit"] for b in all_budgets_status),
                "budgets_exceeding_threshold": sum(
                    1 for b in all_budgets_status if b["threshold_exceeded"]
                ),
            },
            "budgets": all_budgets_status if detailed else [],
        }

        self.report_history.append(report)
        return report

    def generate_resource_report(
        self,
        resource_manager,
        detailed: bool = False,
    ) -> Dict:
        """Generate a resource inventory report"""
        summary = resource_manager.get_all_resources_summary()

        resource_list = []
        if detailed:
            for resource in resource_manager.resources.values():
                costs = resource_manager.get_resource_costs(resource.id)
                usage = resource_manager.get_resource_usage(resource.id)

                resource_list.append(
                    {
                        "id": resource.id,
                        "name": resource.name,
                        "type": resource.type.value,
                        "provider": resource.provider.value,
                        "region": resource.region,
                        "status": resource.status,
                        "created_at": resource.created_at.isoformat(),
                        "cost_records": len(costs),
                        "usage_records": len(usage),
                    }
                )

        report = {
            "report_type": "resource_report",
            "generated_at": datetime.now().isoformat(),
            "summary": summary,
            "resources": resource_list,
        }

        self.report_history.append(report)
        return report

    def generate_monitoring_report(
        self,
        monitoring_system,
        resource_ids: Optional[List[str]] = None,
    ) -> Dict:
        """Generate a monitoring and health report"""
        if resource_ids is None:
            resource_ids = list(monitoring_system.metrics.keys())

        resources_health = []

        for resource_id in resource_ids:
            health = monitoring_system.get_health_status(resource_id)
            summary = monitoring_system.get_resource_summary(resource_id)

            resources_health.append(
                {
                    "resource_id": resource_id,
                    "health_status": health,
                    "metric_count": summary.get("total_observations", 0),
                }
            )

        critical_count = sum(
            1 for r in resources_health if r["health_status"]["status"] == "critical"
        )
        warning_count = sum(
            1 for r in resources_health if r["health_status"]["status"] == "warning"
        )
        healthy_count = sum(
            1 for r in resources_health if r["health_status"]["status"] == "healthy"
        )

        report = {
            "report_type": "monitoring_report",
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_resources_monitored": len(resources_health),
                "healthy": healthy_count,
                "warning": warning_count,
                "critical": critical_count,
            },
            "resources": resources_health,
        }

        self.report_history.append(report)
        return report

    def generate_alerts_report(
        self,
        alert_system,
        include_acknowledged: bool = False,
    ) -> Dict:
        """Generate an alerts and incidents report"""
        all_alerts = alert_system.list_alerts()

        if not include_acknowledged:
            all_alerts = [a for a in all_alerts if not a.acknowledged]

        by_severity = {"critical": 0, "warning": 0, "info": 0}
        for alert in all_alerts:
            if alert.severity.value in by_severity:
                by_severity[alert.severity.value] += 1

        alerts_list = [
            {
                "id": a.id,
                "title": a.title,
                "severity": a.severity.value,
                "resource_id": a.resource_id,
                "created_at": a.created_at.isoformat(),
                "acknowledged": a.acknowledged,
            }
            for a in all_alerts[:50]  # Limit to last 50
        ]

        report = {
            "report_type": "alerts_report",
            "generated_at": datetime.now().isoformat(),
            "summary": {
                "total_unacknowledged": sum(
                    1 for a in all_alerts if not a.acknowledged
                ),
                "critical": by_severity["critical"],
                "warning": by_severity["warning"],
                "info": by_severity["info"],
            },
            "alerts": alerts_list,
        }

        self.report_history.append(report)
        return report

    def generate_optimization_report(
        self,
        optimization_engine,
    ) -> Dict:
        """Generate optimization recommendations report"""
        summary = optimization_engine.get_optimization_summary()
        recommendations = optimization_engine.get_recommendations()

        top_recs = sorted(
            recommendations, key=lambda r: r.estimated_savings, reverse=True
        )[:20]

        recs_list = [
            {
                "id": r.id,
                "resource_id": r.resource_id,
                "title": r.title,
                "priority": r.priority,
                "estimated_savings": r.estimated_savings,
            }
            for r in top_recs
        ]

        report = {
            "report_type": "optimization_report",
            "generated_at": datetime.now().isoformat(),
            "summary": summary,
            "top_recommendations": recs_list,
        }

        self.report_history.append(report)
        return report

    def generate_executive_summary(
        self,
        budget_manager,
        resource_manager,
        monitoring_system,
        alert_system,
        optimization_engine,
    ) -> Dict:
        """Generate an executive summary combining all metrics"""
        cost_report = self.generate_cost_report(budget_manager, detailed=False)
        resource_report = self.generate_resource_report(resource_manager, detailed=False)
        alerts_report = self.generate_alerts_report(alert_system, include_acknowledged=False)
        opt_report = self.generate_optimization_report(optimization_engine)

        report = {
            "report_type": "executive_summary",
            "generated_at": datetime.now().isoformat(),
            "financial_summary": cost_report["summary"],
            "operational_summary": resource_report["summary"],
            "alerts_summary": alerts_report["summary"],
            "optimization_summary": opt_report["summary"],
            "key_metrics": {
                "avg_budget_utilization": sum(
                    b["percentage_used"]
                    for b in budget_manager.get_all_budgets_status()
                )
                / max(len(budget_manager.budgets), 1),
                "resources_monitored": len(monitoring_system.metrics),
                "active_alerts": alerts_report["summary"]["total_unacknowledged"],
                "potential_monthly_savings": opt_report["summary"][
                    "total_potential_savings"
                ],
            },
        }

        self.report_history.append(report)
        return report

    def export_to_json(self, report: Dict, filename: Optional[str] = None) -> str:
        """Export a report to JSON format"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_type = report.get("report_type", "report")
            filename = f"finops_report_{report_type}_{timestamp}.json"

        with open(filename, "w") as f:
            json.dump(report, f, indent=2, default=str)

        return filename

    def export_to_csv(self, report: Dict, filename: Optional[str] = None) -> str:
        """Export report to CSV format (for tabular data)"""
        try:
            import csv
        except ImportError:
            raise ImportError("CSV export requires csv module")

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_type = report.get("report_type", "report")
            filename = f"finops_report_{report_type}_{timestamp}.csv"

        # Handle different report types
        report_type = report.get("report_type")

        if report_type == "cost_report":
            rows = report.get("budgets", [])
            fieldnames = [
                "budget_id",
                "budget_name",
                "monthly_limit",
                "monthly_spent",
                "percentage_used",
            ]
        elif report_type == "alerts_report":
            rows = report.get("alerts", [])
            fieldnames = ["id", "title", "severity", "resource_id", "created_at"]
        else:
            # Generic export
            rows = report.get("resources", []) or report.get("budgets", [])
            fieldnames = list(rows[0].keys()) if rows else []

        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        return filename

    def get_report_history(
        self, report_type: Optional[str] = None
    ) -> List[Dict]:
        """Get history of generated reports"""
        if report_type:
            return [
                r for r in self.report_history if r.get("report_type") == report_type
            ]
        return self.report_history
