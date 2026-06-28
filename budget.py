class BudgetPlanner:
    def __init__(self, monthly_budget, cost_per_kwh):
        self.monthly_budget = monthly_budget
        self.cost_per_kwh = cost_per_kwh
        self.total_spent = 0

    def update_spending(self, usage_kwh):
        cost = usage_kwh * self.cost_per_kwh
        self.total_spent += cost
        return cost

    def is_within_budget(self):
        return self.total_spent <= self.monthly_budget