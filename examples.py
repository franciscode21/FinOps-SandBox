"""
Complete example demonstrating all FinOps capabilities
"""

from finops import (
    ResourceManager,
    BudgetManager,
    MonitoringSystem,
    AlertSystem,
    OptimizationEngine,
    ReportGenerator,
)
from finops.models import (
    CloudProvider,
    ResourceType,
    CostData,
    UsageMetric,
    AlertSeverity,
)
from datetime import datetime, timedelta
import random


def main():
    """Demonstrate FinOps library usage"""

    print("=" * 60)
    print("FinOps Management System - Complete Example")
    print("=" * 60)

    # Initialize all components
    resource_mgr = ResourceManager()
    budget_mgr = BudgetManager()
    monitoring = MonitoringSystem()
    alerts = AlertSystem()
    optimizer = OptimizationEngine()
    reporter = ReportGenerator()

    # PART 1: Create Resources
    print("\n1. Creating Cloud Resources...")
    print("-" * 60)

    resources = [
        resource_mgr.create_resource(
            id="aws-instance-1",
            name="Web Server Production",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
            tags={"env": "production", "team": "backend"},
        ),
        resource_mgr.create_resource(
            id="aws-db-1",
            name="Production Database",
            resource_type=ResourceType.DATABASE,
            provider=CloudProvider.AWS,
            region="us-east-1",
            tags={"env": "production", "team": "database"},
        ),
        resource_mgr.create_resource(
            id="gcp-storage-1",
            name="Data Lake Storage",
            resource_type=ResourceType.STORAGE,
            provider=CloudProvider.GCP,
            region="us-central1",
            tags={"env": "production", "team": "data"},
        ),
        resource_mgr.create_resource(
            id="azure-vm-dev",
            name="Dev/Test VM",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AZURE,
            region="eastus",
            tags={"env": "development"},
        ),
    ]

    for resource in resources:
        print(f"[OK] Created: {resource.name} ({resource.id})")

    # PART 2: Create Budgets
    print("\n2. Creating Budgets...")
    print("-" * 60)

    prod_budget = budget_mgr.create_budget(
        id="budget-prod",
        name="Production Environment",
        monthly_limit=10000,
        alert_threshold=0.8,
        resources=["aws-instance-1", "aws-db-1", "gcp-storage-1"],
    )

    dev_budget = budget_mgr.create_budget(
        id="budget-dev",
        name="Development Environment",
        monthly_limit=2000,
        alert_threshold=0.75,
        resources=["azure-vm-dev"],
    )

    print(f"[OK] Created: {prod_budget.name} - ${prod_budget.monthly_limit}/month")
    print(f"[OK] Created: {dev_budget.name} - ${dev_budget.monthly_limit}/month")

    # PART 3: Record Costs
    print("\n3. Recording Cost Data...")
    print("-" * 60)

    cost_configs = {
        "aws-instance-1": {"daily": 25.50, "budget": "budget-prod"},
        "aws-db-1": {"daily": 45.00, "budget": "budget-prod"},
        "gcp-storage-1": {"daily": 15.30, "budget": "budget-prod"},
        "azure-vm-dev": {"daily": 8.50, "budget": "budget-dev"},
    }

    # Simulate 30 days of cost data
    for resource_id, config in cost_configs.items():
        for day in range(30):
            cost_date = datetime.now() - timedelta(days=30 - day)
            daily_cost = config["daily"]

            cost_data = CostData(
                resource_id=resource_id,
                daily_cost=daily_cost,
                monthly_cost=daily_cost * 30,
                date=cost_date,
                details={"compute": daily_cost * 0.7, "network": daily_cost * 0.3},
            )

            resource_mgr.record_cost(resource_id, cost_data)
            budget_mgr.record_spending(
                config["budget"],
                {
                    "amount": daily_cost,
                    "resource_id": resource_id,
                    "category": "compute",
                },
            )

    print("[OK] Recorded 30 days of cost data for all resources")

    # PART 4: Record Usage Metrics
    print("\n4. Recording Usage Metrics...")
    print("-" * 60)

    metrics_config = {
        "aws-instance-1": [
            ("cpu_usage", "percent", 65),
            ("memory_usage", "percent", 72),
            ("network_in", "MB", 1500),
        ],
        "aws-db-1": [
            ("query_latency", "ms", 45),
            ("connection_count", "count", 250),
            ("disk_usage", "percent", 55),
        ],
        "gcp-storage-1": [
            ("storage_usage", "GB", 2500),
            ("request_rate", "req/s", 150),
            ("retrieval_latency", "ms", 120),
        ],
    }

    # Simulate metrics for monitoring
    for resource_id, metrics in metrics_config.items():
        for day in range(10):
            metric_time = datetime.now() - timedelta(days=10 - day)

            for metric_name, unit, base_value in metrics:
                # Add some randomness
                value = base_value + random.uniform(-10, 10)
                metric = UsageMetric(
                    resource_id=resource_id,
                    metric_name=metric_name,
                    value=value,
                    unit=unit,
                    timestamp=metric_time,
                )
                resource_mgr.record_usage(resource_id, metric)
                monitoring.record_metric(resource_id, metric_name, value, unit)

    print("[OK] Recorded usage metrics for all resources")

    # PART 5: Set Monitoring Baselines
    print("\n5. Setting Monitoring Baselines...")
    print("-" * 60)

    monitoring.set_baseline("aws-instance-1", "cpu_usage", 60)
    monitoring.set_baseline("aws-instance-1", "memory_usage", 70)
    monitoring.set_baseline("aws-db-1", "query_latency", 50)
    print("[OK] Baselines set for anomaly detection")

    # PART 6: Create Alert Rules
    print("\n6. Setting Up Alert Rules...")
    print("-" * 60)

    def budget_threshold_rule(context):
        percentage = context.get("budget_utilization", 0)
        threshold = context.get("threshold", 80)
        return percentage > threshold

    def high_cost_spike_rule(context):
        daily_cost = context.get("daily_cost", 0)
        baseline = context.get("baseline_cost", 100)
        return daily_cost > baseline * 1.5

    alerts.create_rule(
        name="Budget Threshold Alert",
        condition=budget_threshold_rule,
        alert_config={
            "title": "Budget Threshold Exceeded",
            "message": "Budget utilization has exceeded the threshold",
            "severity": AlertSeverity.WARNING,
        },
    )

    alerts.create_rule(
        name="Cost Spike Alert",
        condition=high_cost_spike_rule,
        alert_config={
            "title": "Unexpected Cost Spike",
            "message": "Daily cost has increased beyond normal expectations",
            "severity": AlertSeverity.CRITICAL,
        },
    )

    print("[OK] Alert rules created")

    # PART 7: Check Budget Status and Trigger Alerts
    print("\n7. Budget Status & Alert Check...")
    print("-" * 60)

    for budget in budget_mgr.list_budgets():
        status = budget_mgr.get_budget_status(budget.id)
        print(f"\nBudget: {status['budget_name']}")
        print(f"  Limit: ${status['monthly_limit']:.2f}")
        print(f"  Spent: ${status['monthly_spent']:.2f}")
        print(f"  Utilization: {status['percentage_used']:.1f}%")
        print(f"  Status: {' THRESHOLD EXCEEDED' if status['threshold_exceeded'] else '[OK] OK'}")

        # Trigger alert if threshold exceeded
        if status["threshold_exceeded"]:
            alerts.check_rules(
                {
                    "resource_id": budget.id,
                    "budget_utilization": status["percentage_used"],
                    "threshold": status["alert_threshold"] * 100,
                }
            )

    # PART 8: Generate Optimization Recommendations
    print("\n8. Optimization Recommendations...")
    print("-" * 60)

    # Create some mock resource metrics for optimization analysis
    resource_metrics = {
        "aws-instance-1": {
            "avg_usage": 5,  # Low usage
            "monthly_cost": 765,
            "current_size": "t3.large",
            "recommended_size": "t3.small",
            "potential_savings": 200,
            "uptime_percent": 85,
            "utilization_percent": 40,
        },
        "aws-db-1": {
            "avg_usage": 50,
            "monthly_cost": 1350,
            "uptime_percent": 95,
            "utilization_percent": 65,
        },
        "gcp-storage-1": {
            "avg_usage": 75,
            "monthly_cost": 459,
            "storage_type": "standard",
            "utilization_percent": 30,
        },
    }

    optimizer.analyze_idle_resources(resources, resource_metrics)
    optimizer.analyze_overprovisioning(resources, resource_metrics)
    optimizer.analyze_reserved_instances(resources, resource_metrics)
    optimizer.analyze_storage_optimization(resources, resource_metrics)

    opt_summary = optimizer.get_optimization_summary()
    print(f"\n[OK] Total Recommendations: {opt_summary['total_recommendations']}")
    print(f"  High Priority: {opt_summary['by_priority']['high']}")
    print(f"  Medium Priority: {opt_summary['by_priority']['medium']}")
    print(f"  Low Priority: {opt_summary['by_priority']['low']}")
    print(f"  Total Potential Savings: ${opt_summary['total_potential_savings']:.2f}")

    # PART 9: Get Alert Statistics
    print("\n9. Alert Statistics...")
    print("-" * 60)

    alert_stats = alerts.get_statistics()
    print(f"Total Alerts: {alert_stats['total_alerts']}")
    print(f"Unacknowledged: {alert_stats['unacknowledged']}")
    print(f"  Critical: {alert_stats['by_severity']['critical']}")
    print(f"  Warning: {alert_stats['by_severity']['warning']}")
    print(f"  Info: {alert_stats['by_severity']['info']}")

    # PART 10: Generate Reports
    print("\n10. Generating Reports...")
    print("-" * 60)

    exec_summary = reporter.generate_executive_summary(
        budget_mgr, resource_mgr, monitoring, alerts, optimizer
    )

    print(f"[OK] Executive Summary Generated")
    print(f"  Resources Active: {resource_mgr.get_all_resources_summary()['total_resources']}")
    print(f"  Total Spent: ${exec_summary['financial_summary']['total_spent']:.2f}")
    print(f"  Active Alerts: {exec_summary['alerts_summary']['total_unacknowledged']}")
    print(f"  Potential Savings: ${exec_summary['key_metrics']['potential_monthly_savings']:.2f}")

    # Export reports
    json_file = reporter.export_to_json(exec_summary, "finops_executive_summary.json")
    print(f"\n[OK] Report exported: {json_file}")

    # PART 11: Resource Summary
    print("\n11. Resource Summary...")
    print("-" * 60)

    summary = resource_mgr.get_all_resources_summary()
    print(f"Total Resources: {summary['total_resources']}")
    print(f"By Provider: {summary['by_provider']}")
    print(f"By Type: {summary['by_type']}")
    print(f"By Region: {summary['by_region']}")

    # PART 12: Monitoring Health Check
    print("\n12. Resource Health Status...")
    print("-" * 60)

    for resource_id in resource_metrics.keys():
        health = monitoring.get_health_status(resource_id)
        print(
            f"{resource_id}: {health['status'].upper()} "
            f"({health['anomalies_detected']} anomalies)"
        )

    print("\n" + "=" * 60)
    print("[OK] FinOps Example Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
