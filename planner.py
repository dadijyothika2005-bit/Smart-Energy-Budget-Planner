class PlannerEngine:
    def __init__(self, usage_logs):
        self.usage_logs = usage_logs

    def suggest_savings(self):
        avg_usage = sum(self.usage_logs) / len(self.usage_logs)
        return f"Try reducing daily usage below {avg_usage:.2f} kWh for savings."