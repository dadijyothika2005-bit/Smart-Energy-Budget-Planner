import matplotlib.pyplot as plt

def plot_usage(usage_data):
    days = list(range(1, len(usage_data) + 1))
    plt.plot(days, usage_data, marker='o')
    plt.title("Energy Usage Over Time")
    plt.xlabel("Day")
    plt.ylabel("kWh")
    plt.grid(True)
    plt.show()