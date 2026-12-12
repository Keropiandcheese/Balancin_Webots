# analisis.py: métricas y gráfica de una corrida del balancín
# Uso: python analisis.py log_kp100_kd1.csv

import os
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---- Parámetros de análisis ----
UMBRAL_DEG = 1.0     # se considera "recuperado" si |pitch| < 1 grado
VENTANA_S = 2.0      # debe mantenerse dentro del umbral durante 2 s

# Instantes (en segundos) en que ocurren los empujones, leídos de la gráfica.
# Ajústalos a los tiempos reales de tu corrida.
EVENTOS = [4.1, 5.5, 7.4, 8.1, 11.5, 17.5]

# ---- Lectura de datos ----
archivo = sys.argv[1] if len(sys.argv) > 1 else "balance_log.csv"
df = pd.read_csv(archivo)

df["pitch_deg"] = np.degrees(df["pitch"])
df["target_deg"] = np.degrees(df["target"])
df["error_deg"] = df["pitch_deg"] - df["target_deg"]

# Paso de muestreo real del CSV y número de muestras de la ventana
dt = df["time"].diff().median()
n_ventana = int(round(VENTANA_S / dt))


def tiempo_recuperacion(t_evento):
    """Tiempo desde t_evento hasta que |pitch| < UMBRAL_DEG durante VENTANA_S.
    Devuelve None si no se recupera antes del final de la corrida."""
    sub = df[df["time"] >= t_evento].reset_index(drop=True)
    dentro = (sub["pitch_deg"].abs() < UMBRAL_DEG).astype(int)
    conteo = dentro.rolling(n_ventana).sum()
    cumple = conteo[conteo == n_ventana].index
    if len(cumple) == 0:
        return None
    inicio = cumple[0] - (n_ventana - 1)
    return round(sub["time"].iloc[inicio] - t_evento, 2)


# ---- Métricas generales ----
rms_error = np.sqrt(np.mean(df["error_deg"] ** 2))
pico_pitch = df["pitch_deg"].abs().max()
pico_error = df["error_deg"].abs().max()

print(f"\nArchivo: {archivo}")
print(f"Duración: {df['time'].iloc[-1]:.2f} s  |  paso de muestreo: {dt * 1000:.1f} ms")
print(f"Error RMS (pitch - referencia): {rms_error:.3f} deg")
print(f"Error máximo de seguimiento:    {pico_error:.2f} deg")
print(f"Pico absoluto de inclinación:   {pico_pitch:.2f} deg")

# ---- Tiempo de recuperación por empujón ----
print("\nRecuperación por empujón:")
print(f"{'Evento (s)':>12} | {'Recuperación (s)':>18}")
print("-" * 35)
for t_ev in EVENTOS:
    t_rec = tiempo_recuperacion(t_ev)
    texto = f"{t_rec:.2f}" if t_rec is not None else "no alcanzado"
    print(f"{t_ev:>12.2f} | {texto:>18}")

# ---- Gráfica ----
plt.figure(figsize=(9, 4))
plt.plot(df["time"], df["pitch_deg"], label="Ángulo medido (pitch)")
plt.plot(df["time"], df["target_deg"], "--", label="Referencia")
for i, t_ev in enumerate(EVENTOS):
    plt.axvline(t_ev, color="gray", linestyle=":", linewidth=0.8,
                label="Empujón" if i == 0 else None)
plt.xlabel("Tiempo (s)")
plt.ylabel("Ángulo (°)")
plt.title(f"Respuesta del balance: {os.path.basename(archivo)}")
plt.legend()
plt.grid(True)
plt.tight_layout()

salida = os.path.splitext(archivo)[0] + ".png"
plt.savefig(salida, dpi=150)
print(f"\nGráfica guardada en: {salida}")
plt.show()