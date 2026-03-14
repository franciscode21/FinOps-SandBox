"""
Budget Manager for FinOps
Handles budgets, cost tracking, and spending management
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from .models import Budget, CostData


class BudgetManager:
    """Manages budgets and cost tracking"""

    def __init__(self):
        self.budgets: Dict[str, Budget] = {}
        self.spending_history: Dict[str, List[Dict]] = {}

    def create_budget(
        self,
        id: str,
        name: str,
        monthly_limit: float,
        alert_threshold: float = 0.8,
        resources: List[str] = None,
    ) -> Budget:
        """Create a new budget"""
        if id in self.budgets:
            raise ValueError(f"Budget {id} already exists")

        budget = Budget(
            id=id,
            name=name,
            monthly_limit=monthly_limit,
            alert_threshold=alert_threshold,
            resources=resources or [],
        )
        self.budgets[id] = budget
        self.spending_history[id] = []
        return budget

    def read_budget(self, budget_id: str) -> Optional[Budget]:
        """Retrieve a budget by ID"""
        return self.budgets.get(budget_id)

    def list_budgets(self) -> List[Budget]:
        """List all budgets"""
        return list(self.budgets.values())

    def update_budget(
        self,
        budget_id: str,
        monthly_limit: Optional[float] = None,
        alert_threshold: Optional[float] = None,
        resources: Optional[List[str]] = None,
    ) -> Optional[Budget]:
        """Update a budget"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        if monthly_limit is not None:
            budget.monthly_limit = monthly_limit
        if alert_threshold is not None:
            budget.alert_threshold = alert_threshold
        if resources is not None:
            budget.resources = resources

        return budget

    def delete_budget(self, budget_id: str) -> bool:
        """Delete a budget"""
        if budget_id not in self.budgets:
            raise ValueError(f"Budget {budget_id} not found")

        del self.budgets[budget_id]
        if budget_id in self.spending_history:
            del self.spending_history[budget_id]
        return True

    def record_spending(self, budget_id: str, cost: Dict) -> Dict:
        """Record spending against a budget"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        spending_record = {
            "amount": cost.get("amount", 0),
            "resource_id": cost.get("resource_id"),
            "timestamp": datetime.now(),
            "category": cost.get("category", "other"),
        }

        self.spending_history[budget_id].append(spending_record)
        budget.spent_amount += spending_record["amount"]

        return spending_record

    def get_monthly_spending(self, budget_id: str, month_offset: int = 0) -> float:
        """Get spending for a specific month (0 = current month)"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        now = datetime.now()
        target_date = now - timedelta(days=30 * month_offset)
        month_start = target_date.replace(day=1)

        if month_offset == 0:
            month_end = now
        else:
            next_month = month_start + timedelta(days=32)
            month_end = next_month.replace(day=1) - timedelta(days=1)

        spending = sum(
            record["amount"]
            for record in self.spending_history.get(budget_id, [])
            if month_start <= record["timestamp"] <= month_end
        )

        return spending

    def get_budget_status(self, budget_id: str) -> Dict:
        """Get current status of a budget"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        monthly_spend = self.get_monthly_spending(budget_id)
        percentage_used = (monthly_spend / budget.monthly_limit) * 100 if budget.monthly_limit > 0 else 0

        return {
            "budget_id": budget_id,
            "budget_name": budget.name,
            "monthly_limit": budget.monthly_limit,
            "monthly_spent": monthly_spend,
            "remaining": budget.monthly_limit - monthly_spend,
            "percentage_used": percentage_used,
            "alert_threshold": budget.alert_threshold,
            "threshold_exceeded": percentage_used >= (budget.alert_threshold * 100),
        }

    def get_all_budgets_status(self) -> List[Dict]:
        """Get status of all budgets"""
        return [self.get_budget_status(budget_id) for budget_id in self.budgets.keys()]

    def add_resource_to_budget(self, budget_id: str, resource_id: str) -> Budget:
        """Add a resource to a budget"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        if resource_id not in budget.resources:
            budget.resources.append(resource_id)

        return budget

    def remove_resource_from_budget(self, budget_id: str, resource_id: str) -> Budget:
        """Remove a resource from a budget"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        if resource_id in budget.resources:
            budget.resources.remove(resource_id)

        return budget

    def forecast_spending(self, budget_id: str, days: int = 30) -> Dict:
        """Forecast spending for the next n days based on trend"""
        budget = self.budgets.get(budget_id)
        if not budget:
            raise ValueError(f"Budget {budget_id} not found")

        # Calculate daily average from last 7 days
        history = self.spending_history.get(budget_id, [])
        if not history:
            return {
                "budget_id": budget_id,
                "forecast_days": days,
                "daily_average": 0,
                "projected_spending": 0,
                "warning": "Insufficient data",
            }

        now = datetime.now()
        seven_days_ago = now - timedelta(days=7)

        recent_spending = sum(
            record["amount"]
            for record in history
            if record["timestamp"] >= seven_days_ago
        )

        daily_average = recent_spending / 7
        projected = daily_average * days

        return {
            "budget_id": budget_id,
            "forecast_days": days,
            "daily_average": daily_average,
            "projected_spending": projected,
            "budget_impact": projected / budget.monthly_limit if budget.monthly_limit > 0 else 0,
        }
