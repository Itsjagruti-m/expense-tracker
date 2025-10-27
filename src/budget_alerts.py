import pandas as pd


class BudgetManager:
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.default_budgets = {
            'Food': 500,
            'Transport': 300,
            'Entertainment': 200,
            'Utilities': 400,
            'Shopping': 300,
            'Healthcare': 250,
            'Other': 200
        }
        self.budgets = self.default_budgets.copy()

    def set_budget(self, category, amount):
        """Set budget for a specific category"""
        self.budgets[category] = float(amount)

    def get_budget(self, category):
        """Get budget for a specific category"""
        return self.budgets.get(category, 0)

    def get_all_budgets(self):
        """Get all budget settings"""
        return self.budgets

    def update_budgets(self, budget_dict):
        """Update multiple budgets at once"""
        self.budgets.update(budget_dict)

    def reset_budgets(self):
        """Reset to default budgets"""
        self.budgets = self.default_budgets.copy()

    def get_category_spending(self):
        """Get current spending by category"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return {}

        # Filter for current month
        current_month = pd.Timestamp.now().month
        current_year = pd.Timestamp.now().year
        mask = (df['Date'].dt.month == current_month) & \
               (df['Date'].dt.year == current_year)
        current_month_df = df[mask]

        if current_month_df.empty:
            return {}

        spending = current_month_df.groupby('Category')['Amount'].sum()
        return spending.to_dict()

    def check_budget_status(self):
        """Check budget status for all categories"""
        spending = self.get_category_spending()
        status = []

        for category, budget in self.budgets.items():
            spent = spending.get(category, 0)
            remaining = budget - spent
            percentage = (spent / budget * 100) if budget > 0 else 0

            alert_level = 'safe'
            if percentage >= 100:
                alert_level = 'exceeded'
            elif percentage >= 80:
                alert_level = 'warning'
            elif percentage >= 60:
                alert_level = 'caution'

            status.append({
                'category': category,
                'budget': budget,
                'spent': spent,
                'remaining': remaining,
                'percentage': round(percentage, 2),
                'alert_level': alert_level
            })

        return status

    def get_alerts(self):
        """Get all budget alerts (warning and exceeded only)"""
        status = self.check_budget_status()
        alerts = [s for s in status if s['alert_level']
                  in ['warning', 'exceeded']]
        return alerts

    def get_exceeded_budgets(self):
        """Get categories that exceeded budget"""
        status = self.check_budget_status()
        exceeded = [s for s in status if s['alert_level'] == 'exceeded']
        return exceeded

    def get_budget_summary(self):
        """Get summary of budget vs spending"""
        status = self.check_budget_status()
        total_budget = sum(self.budgets.values())
        total_spent = sum(s['spent'] for s in status)
        total_remaining = total_budget - total_spent

        return {
            'total_budget': total_budget,
            'total_spent': total_spent,
            'total_remaining': total_remaining,
            'percentage_used': round(
                (total_spent / total_budget * 100) if total_budget > 0 else 0,
                2
            ),
            'categories_exceeded': len(self.get_exceeded_budgets()),
            'categories_warning': len([s for s in status
                                      if s['alert_level'] == 'warning'])
        }

    def get_recommendations(self):
        """Get budget recommendations based on spending"""
        status = self.check_budget_status()
        recommendations = []

        for s in status:
            if s['alert_level'] == 'exceeded':
                recommendations.append(
                    f"⚠️ {s['category']}: You've exceeded your budget by "
                    f"₹{abs(s['remaining']):.2f}. Consider reducing "
                    f"spending in this category."
                )
            elif s['alert_level'] == 'warning':
                recommendations.append(
                    f"⚡ {s['category']}: You've used {s['percentage']}% "
                    f"of your budget. Only ₹{s['remaining']:.2f} remaining."
                )

        if not recommendations:
            recommendations.append(
                "✅ Great job! All spending is within budget limits."
            )

        return recommendations
