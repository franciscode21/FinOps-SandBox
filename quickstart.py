"""
Quick Start Guide - FinOps Library
"""

from finops import (
    ResourceManager,
    BudgetManager,
    MonitoringSystem,
    AlertSystem,
    OptimizationEngine,
    ReportGenerator,
)
from finops.models import CloudProvider, ResourceType, AlertSeverity

# =============================================================================
# STEP 1: Initialize Components
# =============================================================================
print("Step 1: Initializing FinOps components...")
resource_mgr = ResourceManager()
budget_mgr = BudgetManager()
monitoring = MonitoringSystem()
alerts = AlertSystem()
optimizer = OptimizationEngine()
reporter = ReportGenerator()

# =============================================================================
# STEP 2: Create Cloud Resources
# =============================================================================
print("\nStep 2: Creating cloud resources...")

web_server = resource_mgr.create_resource(
    id="web-server-001",
    name="Web Server Prod",
    resource_type=ResourceType.COMPUTE,
    provider=CloudProvider.AWS,
    region="us-east-1",
    tags={"environment": "production", "team": "platform"},
)

database = resource_mgr.create_resource(
    id="db-primary-001",
    name="Primary Database",
    resource_type=ResourceType.DATABASE,
    provider=CloudProvider.AWS,
    region="us-east-1",
    tags={"environment": "production", "team": "data"},
)

print(f"  Created: {web_server.name} (ID: {web_server.id})")
print(f"  Created: {database.name} (ID: {database.id})")

# =============================================================================
# STEP 3: Create Budgets
# =============================================================================
print("\nStep 3: Creating budgets...")

prod_budget = budget_mgr.create_budget(
    id="budget-prod",
    name="Production Environment",
    monthly_limit=5000.0,
    alert_threshold=0.8,  # Alert at 80% utilization
    resources=["web-server-001", "db-primary-001"],
)

print(f"  Created budget: {prod_budget.name}")
print(f"  Monthly limit: ${prod_budget.monthly_limit}")

# =============================================================================
# STEP 4: Record Costs and Spending
# =============================================================================
print("\nStep 4: Recording costs...")

from finops.models import CostData

# Record cost for web server
cost = CostData(
    resource_id="web-server-001",
    daily_cost=50.0,
    monthly_cost=1500.0,
)
resource_mgr.record_cost("web-server-001", cost)

# Record spending in budget
budget_mgr.record_spending(
    "budget-prod",
    {"amount": 50.0, "resource_id": "web-server-001"},
)

print("  Recorded costs for resources")

# =============================================================================
# STEP 5: Record Usage Metrics
# =============================================================================
print("\nStep 5: Recording usage metrics...")

from finops.models import UsageMetric

# Record CPU usage for web server
cpu_metric = UsageMetric(
    resource_id="web-server-001",
    metric_name="cpu_usage",
    value=65.5,
    unit="percent",
)
resource_mgr.record_usage("web-server-001", cpu_metric)
monitoring.record_metric("web-server-001", "cpu_usage", 65.5, "percent")

# Record connections for database
connections = UsageMetric(
    resource_id="db-primary-001",
    metric_name="active_connections",
    value=250,
    unit="count",
)
resource_mgr.record_usage("db-primary-001", connections)
monitoring.record_metric("db-primary-001", "active_connections", 250, "count")

print("  Recorded usage metrics")

# =============================================================================
# STEP 6: Set Monitoring Baselines
# =============================================================================
print("\nStep 6: Setting monitoring baselines...")

monitoring.set_baseline("web-server-001", "cpu_usage", 60)
monitoring.set_baseline("db-primary-001", "active_connections", 200)

print("  Baselines set for anomaly detection")

# =============================================================================
# STEP 7: Check Budget Status
# =============================================================================
print("\nStep 7: Checking budget status...")

status = budget_mgr.get_budget_status("budget-prod")
print(f"  Budget: {status['budget_name']}")
print(f"  Limit: ${status['monthly_limit']:.2f}")
print(f"  Spent: ${status['monthly_spent']:.2f}")
print(f"  Usage: {status['percentage_used']:.1f}%")
print(f"  Status: {'[OK]' if not status['threshold_exceeded'] else '[WARNING]'}")

# =============================================================================
# STEP 8: Detect Anomalies
# =============================================================================
print("\nStep 8: Detecting anomalies...")

anomaly = monitoring.detect_anomalies(
    "web-server-001", "cpu_usage", threshold_percent=20
)
print(f"  CPU Usage Anomaly: {anomaly['anomaly_detected']}")
if not anomaly["anomaly_detected"]:
    print(f"    Baseline: {anomaly['baseline']}%")
    print(f"    Current: {anomaly['current_average']:.1f}%")
    print(f"    Deviation: {anomaly['deviation_percent']:.1f}%")

# =============================================================================
# STEP 9: Create Alerts
# =============================================================================
print("\nStep 9: Creating alerts...")

alert = alerts.create_alert(
    title="High CPU Usage",
    message="Web server CPU usage is elevated",
    severity=AlertSeverity.WARNING,
    resource_id="web-server-001",
)

print(f"  Created alert: {alert.title} (ID: {alert.id})")

# =============================================================================
# STEP 10: Generate Recommendations
# =============================================================================
print("\nStep 10: Generating optimization recommendations...")

# Create a sample recommendation
rec = optimizer.create_recommendation(
    resource_id="web-server-001",
    title="Optimize Instance Type",
    description="Current instance shows consistent low memory usage",
    estimated_savings=25.0,
    priority="medium",
    action="Resize from t3.large to t3.medium",
)

print(f"  Recommendation: {rec.title}")
print(f"  Estimated savings: ${rec.estimated_savings:.2f}/day")

# =============================================================================
# STEP 11: Get Reports
# =============================================================================
print("\nStep 11: Generating reports...")

# Cost report
cost_report = reporter.generate_cost_report(budget_mgr, detailed=False)
print(f"  Cost report generated")

# Resource report
resource_report = reporter.generate_resource_report(resource_mgr, detailed=False)
print(f"  Resource report generated")

# Alerts report
alerts_report = reporter.generate_alerts_report(alerts)
print(f"  Alerts report generated")

# =============================================================================
# STEP 12: Display Summary
# =============================================================================
print("\n" + "=" * 60)
print("FINOPS SUMMARY")
print("=" * 60)

summary = resource_mgr.get_all_resources_summary()
print(f"\nResources:")
print(f"  Total: {summary['total_resources']}")
print(f"  By provider: {summary['by_provider']}")
print(f"  By type: {summary['by_type']}")

budget_status = budget_mgr.get_budget_status("budget-prod")
print(f"\nBudget Status:")
print(f"  Budget: {budget_status['budget_name']}")
print(f"  Monthly utilization: {budget_status['percentage_used']:.1f}%")

alert_stats = alerts.get_statistics()
print(f"\nAlerts:")
print(f"  Total alerts: {alert_stats['total_alerts']}")
print(f"  Unacknowledged: {alert_stats['unacknowledged']}")

opt_summary = optimizer.get_optimization_summary()
print(f"\nOptimization:")
print(f"  Total recommendations: {opt_summary['total_recommendations']}")
print(f"  Potential savings: ${opt_summary['total_potential_savings']:.2f}")

print("\n" + "=" * 60)
print("Quick start complete! Check examples.py for more features.")
print("=" * 60)
