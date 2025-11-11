import matplotlib.pyplot as plt
import pandas as pd

# Sample data creation
# Replace these with your actual data
data = pd.DataFrame({
    'time': pd.date_range(start='2022-06-06', periods=100, freq='H'),
    'VWC': [0 if i % 10 == 0 else i % 20 for i in range(100)],
    'rainfall': [0.1 * (i % 5) for i in range(100)]
})

# Filter out VWC values equal to 0
filtered_data = data[data['VWC'] != 0]

# Create the plot
fig, ax1 = plt.subplots()

# Plot VWC against time
ax1.plot(filtered_data['time'], filtered_data['VWC'], color='blue', label='VWC')
ax1.set_xlabel('Time')
ax1.set_ylabel('VWC', color='blue')
ax1.tick_params(axis='y', labelcolor='blue')

# Create secondary axis for rainfall
ax2 = ax1.twinx()
ax2.plot(data['time'], data['rainfall'], color='blue', label='Daily Rainfall', alpha=0.6)
ax2.set_ylabel('Rainfall (mm)', color='green')
ax2.tick_params(axis='y', labelcolor='green')

# Optional: add legends
lines, labels = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines + lines2, labels + labels2, loc='upper left')

plt.title('VWC and Daily Rainfall over Time')
plt.show()