"""
Unit tests for FinOps library
"""

import unittest
from datetime import datetime, timedelta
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
    CloudResource,
)


class TestResourceManager(unittest.TestCase):
    """Test ResourceManager functionality"""

    def setUp(self):
        self.resource_mgr = ResourceManager()

    def test_create_resource(self):
        """Test creating a resource"""
        resource = self.resource_mgr.create_resource(
            id="test-1",
            name="Test Resource",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        self.assertEqual(resource.id, "test-1")
        self.assertEqual(resource.name, "Test Resource")
        self.assertIn("test-1", self.resource_mgr.resources)

    def test_create_duplicate_resource_fails(self):
        """Test that creating duplicate resource fails"""
        self.resource_mgr.create_resource(
            id="test-1",
            name="Test",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        with self.assertRaises(ValueError):
            self.resource_mgr.create_resource(
                id="test-1",
                name="Duplicate",
                resource_type=ResourceType.COMPUTE,
                provider=CloudProvider.AWS,
                region="us-east-1",
            )

    def test_read_resource(self):
        """Test reading a resource"""
        self.resource_mgr.create_resource(
            id="test-1",
            name="Test",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        resource = self.resource_mgr.read_resource("test-1")
        self.assertIsNotNone(resource)
        self.assertEqual(resource.name, "Test")

    def test_update_resource(self):
        """Test updating a resource"""
        self.resource_mgr.create_resource(
            id="test-1",
            name="Original",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        updated = self.resource_mgr.update_resource("test-1", name="Updated")
        self.assertEqual(updated.name, "Updated")

    def test_delete_resource(self):
        """Test deleting a resource"""
        self.resource_mgr.create_resource(
            id="test-1",
            name="Test",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        result = self.resource_mgr.delete_resource("test-1")
        self.assertTrue(result)
        self.assertNotIn("test-1", self.resource_mgr.resources)

    def test_list_resources_filter(self):
        """Test listing resources with filters"""
        self.resource_mgr.create_resource(
            id="aws-1",
            name="AWS Resource",
            resource_type=ResourceType.COMPUTE,
            provider=CloudProvider.AWS,
            region="us-east-1",
        )

        self.resource_mgr.create_resource(
            id="gcp-1",
            name="GCP Resource",
            resource_type=ResourceType.STORAGE,
            provider=CloudProvider.GCP,
            region="us-central1",
        )

        aws_resources = self.resource_mgr.list_resources(provider=CloudProvider.AWS)
        self.assertEqual(len(aws_resources), 1)
        self.assertEqual(aws_resources[0].provider, CloudProvider.AWS)


class TestBudgetManager(unittest.TestCase):
    """Test BudgetManager functionality"""

    def setUp(self):
        self.budget_mgr = BudgetManager()

    def test_create_budget(self):
        """Test creating a budget"""
        budget = self.budget_mgr.create_budget(
            id="budget-1",
            name="Production",
            monthly_limit=10000,
        )

        self.assertEqual(budget.id, "budget-1")
        self.assertEqual(budget.monthly_limit, 10000)

    def test_budget_status(self):
        """Test getting budget status"""
        budget_id = self.budget_mgr.create_budget(
            id="budget-1",
            name="Production",
            monthly_limit=1000,
            alert_threshold=0.8,
        ).id

        self.budget_mgr.record_spending(
            budget_id, {"amount": 500, "resource_id": "res-1"}
        )

        status = self.budget_mgr.get_budget_status(budget_id)
        self.assertEqual(status["monthly_spent"], 500)
        self.assertEqual(status["percentage_used"], 50.0)
        self.assertFalse(status["threshold_exceeded"])

    def test_budget_threshold_exceeded(self):
        """Test threshold exceeded detection"""
        budget_id = self.budget_mgr.create_budget(
            id="budget-1",
            name="Production",
            monthly_limit=1000,
            alert_threshold=0.8,
        ).id

        for _ in range(850):
            self.budget_mgr.record_spending(
                budget_id, {"amount": 1, "resource_id": "res-1"}
            )

        status = self.budget_mgr.get_budget_status(budget_id)
        self.assertTrue(status["threshold_exceeded"])

    def test_forecast_spending(self):
        """Test spending forecast"""
        budget_id = self.budget_mgr.create_budget(
            id="budget-1",
            name="Production",
            monthly_limit=10000,
        ).id

        for day in range(7):
            self.budget_mgr.record_spending(
                budget_id, {"amount": 100, "resource_id": "res-1"}
            )

        forecast = self.budget_mgr.forecast_spending(budget_id, days=30)
        self.assertGreater(forecast["projected_spending"], 0)


class TestMonitoringSystem(unittest.TestCase):
    """Test MonitoringSystem functionality"""

    def setUp(self):
        self.monitoring = MonitoringSystem()

    def test_record_metric(self):
        """Test recording a metric"""
        metric = self.monitoring.record_metric(
            "res-1", "cpu_usage", 75.5, "percent"
        )

        self.assertEqual(metric.resource_id, "res-1")
        self.assertEqual(metric.value, 75.5)

    def test_get_metrics(self):
        """Test retrieving metrics"""
        self.monitoring.record_metric("res-1", "cpu_usage", 75)
        self.monitoring.record_metric("res-1", "cpu_usage", 80)

        metrics = self.monitoring.get_metrics("res-1", "cpu_usage")
        self.assertEqual(len(metrics), 2)

    def test_metric_statistics(self):
        """Test calculating metric statistics"""
        for value in [60, 70, 80]:
            self.monitoring.record_metric("res-1", "cpu_usage", value)

        stats = self.monitoring.get_metric_statistics("res-1", "cpu_usage")
        self.assertEqual(stats["min"], 60)
        self.assertEqual(stats["max"], 80)
        self.assertEqual(stats["avg"], 70)

    def test_anomaly_detection(self):
        """Test anomaly detection"""
        self.monitoring.set_baseline("res-1", "cpu_usage", 50)

        for _ in range(5):
            self.monitoring.record_metric("res-1", "cpu_usage", 90)

        anomaly = self.monitoring.detect_anomalies("res-1", "cpu_usage", threshold_percent=20)
        self.assertTrue(anomaly["anomaly_detected"])


class TestAlertSystem(unittest.TestCase):
    """Test AlertSystem functionality"""

    def setUp(self):
        self.alerts = AlertSystem()

    def test_create_alert(self):
        """Test creating an alert"""
        alert = self.alerts.create_alert(
            title="Test Alert",
            message="This is a test",
            severity=AlertSeverity.WARNING,
        )

        self.assertEqual(alert.title, "Test Alert")
        self.assertEqual(alert.severity, AlertSeverity.WARNING)
        self.assertFalse(alert.acknowledged)

    def test_list_alerts(self):
        """Test listing alerts"""
        self.alerts.create_alert("Alert 1", "Msg", AlertSeverity.WARNING)
        self.alerts.create_alert("Alert 2", "Msg", AlertSeverity.CRITICAL)

        all_alerts = self.alerts.list_alerts()
        self.assertEqual(len(all_alerts), 2)

    def test_acknowledge_alert(self):
        """Test acknowledging an alert"""
        alert = self.alerts.create_alert(
            "Test", "Msg", AlertSeverity.INFO
        )

        self.alerts.acknowledge_alert(alert.id)
        updated = self.alerts.get_alert(alert.id)
        self.assertTrue(updated.acknowledged)

    def test_alert_rules(self):
        """Test alert rules"""
        def test_condition(context):
            return context.get("value", 0) > 100

        self.alerts.create_rule(
            name="High Value",
            condition=test_condition,
            alert_config={"title": "High Value Alert", "severity": AlertSeverity.WARNING},
        )

        triggered = self.alerts.check_rules({"value": 150})
        self.assertEqual(len(triggered), 1)

        triggered = self.alerts.check_rules({"value": 50})
        self.assertEqual(len(triggered), 0)


class TestOptimizationEngine(unittest.TestCase):
    """Test OptimizationEngine functionality"""

    def setUp(self):
        self.optimizer = OptimizationEngine()

    def test_create_recommendation(self):
        """Test creating a recommendation"""
        rec = self.optimizer.create_recommendation(
            resource_id="res-1",
            title="Downsize",
            description="Resource is oversized",
            estimated_savings=100.0,
        )

        self.assertEqual(rec.resource_id, "res-1")
        self.assertEqual(rec.estimated_savings, 100.0)

    def test_get_recommendations(self):
        """Test retrieving recommendations"""
        self.optimizer.create_recommendation(
            "res-1", "Rec 1", "Desc", 100, priority="high"
        )
        self.optimizer.create_recommendation(
            "res-1", "Rec 2", "Desc", 50, priority="low"
        )

        recs = self.optimizer.get_recommendations("res-1")
        self.assertEqual(len(recs), 2)

    def test_total_savings(self):
        """Test calculating total savings"""
        self.optimizer.create_recommendation("res-1", "Rec 1", "Desc", 100)
        self.optimizer.create_recommendation("res-1", "Rec 2", "Desc", 50)

        total = self.optimizer.get_total_savings("res-1")
        self.assertEqual(total, 150)


class TestReportGenerator(unittest.TestCase):
    """Test ReportGenerator functionality"""

    def setUp(self):
        self.reporter = ReportGenerator()
        self.budget_mgr = BudgetManager()
        self.resource_mgr = ResourceManager()
        self.monitoring = MonitoringSystem()
        self.alerts = AlertSystem()
        self.optimizer = OptimizationEngine()

    def test_generate_cost_report(self):
        """Test generating a cost report"""
        self.budget_mgr.create_budget(
            id="budget-1", name="Test", monthly_limit=1000
        )

        report = self.reporter.generate_cost_report(self.budget_mgr)

        self.assertEqual(report["report_type"], "cost_report")
        self.assertIn("summary", report)

    def test_generate_executive_summary(self):
        """Test generating executive summary"""
        report = self.reporter.generate_executive_summary(
            self.budget_mgr,
            self.resource_mgr,
            self.monitoring,
            self.alerts,
            self.optimizer,
        )

        self.assertEqual(report["report_type"], "executive_summary")
        self.assertIn("key_metrics", report)


if __name__ == "__main__":
    unittest.main()
