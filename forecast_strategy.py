class ForecastStrategy:
    def forecast(self, usage_history):
        raise NotImplementedError

class LinearForecast(ForecastStrategy):
    def forecast(self, usage_history):
        return sum(usage_history) / len(usage_history)

class MLForecast(ForecastStrategy):
    def forecast(self, usage_history):
        from sklearn.linear_model import LinearRegression
        import numpy as np
        model = LinearRegression()
        X = np.array(range(len(usage_history))).reshape(-1, 1)
        y = np.array(usage_history)
        model.fit(X, y)
        return model.predict([[len(usage_history) + 1]])[0]