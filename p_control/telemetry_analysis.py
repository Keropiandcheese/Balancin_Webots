import pandas as pd
import matplotlib.pyplot as plt

path = r"C:\Users\zoarn\Documents\Balancin\controllers\p_control\balance_log.csv"

df = pd.read_csv(path)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)

ax1.plot(df["time"], df["pitch"], label="Pitch")
ax1.plot(df["time"], df["target"], label="Target")
ax1.set_ylabel("Ángulo (rad)")
ax1.legend()
ax1.grid(True)

ax2.plot(df["time"], df["speed"], label="Velocidad de ruedas", color="tab:orange")
ax2.set_xlabel("Tiempo (s)")
ax2.set_ylabel("Velocidad (rad/s)")
ax2.legend()
ax2.grid(True)

plt.tight_layout()
plt.show()