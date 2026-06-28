class Predictor:
    def __init__(self, strategy):
        self.strategy = strategy

    def forecast_next(self, usage_history):
        return self.strategy.forecast(usage_history)