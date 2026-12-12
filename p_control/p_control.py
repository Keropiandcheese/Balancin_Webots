import csv
from controller import Robot, Keyboard

# --- Parámetros de tiempo de simulación ---
TIME_STEP = 8 # Paso de simulación en ms (1000 / 8 = 125 Hz)
dt = TIME_STEP / 1000.0 # Paso en segundos para derivadas y temporizadores

# ---- Lazo interno: control PD de balance ----
SIGN = 1.0 # Sentido de giro del motor respecto a la inclinación
KP = 100 # Ganancia proporcional (responde al error de inclinación)
KD = 1 # Ganancia derivativa (amortigua según velocidad angular)
D_FILTER = 0.2 # Suavizado del filtro pasa-bajas para la velocidad angular (0 a 1)
MAX_SPEED = 100.0 # Límite de velocidad angular de las ruedas (rad/s)

# ---- Lazo externo: control de centrado por velocidad ----
KV = 0.029 # Ganancia sobre la velocidad de ruedas para frenar desplazamientos
OUTER_SIGN = -1.0 # Sentido de inclinación compensatoria
MAX_LEAN = 0.07 # Inclinación máxima que puede pedir el lazo externo (rad)
X_FILTER = 0.101 # Suavizado del filtro pasa-bajas para la velocidad de ruedas (0 a 1)

# ---- Perturbaciones manuales (arriba/abajo) ----
PUSH_LEAN = 0.08 # Inclinación objetivo temporal al simular un empujón (rad)
PUSH_TIME = 0.5 # Duración del empujón en segundos

# ---- Giro diferencial (izquierda/derecha) ----
TURN_MAX = 6.0 # Diferencial máximo de velocidad entre ruedas (rad/s)
TURN_HOLD = 0.3 # Tiempo que se mantiene el giro tras soltar la tecla (s)
TURN_FILTER = 0.05 # Suavizado progresivo del comando de giro (0 a 1)
TURN_SIGN = 1.0 # Sentido del giro

stopped = False # True cuando se pulsa S: motores detenidos

# --- Inicialización de robot, sensores y actuadores ---
robot = Robot()

keyboard = Keyboard()
keyboard.enable(TIME_STEP)

imu = robot.getDevice("imu") # Unidad inercial para medir orientación
imu.enable(TIME_STEP)

left = robot.getDevice("left wheel motor")
right = robot.getDevice("right wheel motor")

left_sensor = left.getPositionSensor() # Encoders de posición angular de cada rueda
right_sensor = right.getPositionSensor()
left_sensor.enable(TIME_STEP)
right_sensor.enable(TIME_STEP)

# Modo velocidad continua (posición infinita) con motores detenidos al inicio
left.setPosition(float("inf"))
right.setPosition(float("inf"))
left.setVelocity(0.0)
right.setVelocity(0.0)

# --- Registro de datos en CSV ---
log_file = open("balance_log.csv", "w", newline="")
writer = csv.writer(log_file)
writer.writerow(["time", "pitch", "target", "error", "speed", "x"])
sim_time = 0.0

# --- Estados previos, filtros y temporizadores ---
prev_pitch = None
dpitch_f = 0.0 # Velocidad angular de cabeceo filtrada

prev_x = None
dx_f = 0.0 # Velocidad promedio de ruedas filtrada

push_offset = 0.0
push_timer = 0.0

turn_target = 0.0
turn_timer = 0.0
turn_cmd = 0.0 # Comando de giro suavizado

print("ARRIBA/ABAJO: Empujones | IZQUIERDA/DERECHA: Giro suave | S: Stop")

# --- Bucle principal de control ---
while robot.step(TIME_STEP) != -1:
    _, pitch, _ = imu.getRollPitchYaw() # Ángulo de inclinación frontal/trasera (rad)
    x = 0.5 * (left_sensor.getValue() + right_sensor.getValue()) # Posición promedio de ruedas

    # Lee teclas en cola y actualiza empujones, giros o parada
    key = keyboard.getKey()
    while key != -1:
        if key == Keyboard.UP and push_timer <= 0:
            push_offset = -PUSH_LEAN
            push_timer = PUSH_TIME
            print("Empujón adelante")
        elif key == Keyboard.DOWN and push_timer <= 0:
            push_offset = PUSH_LEAN
            push_timer = PUSH_TIME
            print("Empujón atrás")
        elif key == Keyboard.LEFT:
            if turn_timer <= 0:
                print("Giro izquierda")
            turn_target = TURN_MAX * TURN_SIGN
            turn_timer = TURN_HOLD
        elif key == Keyboard.RIGHT:
            if turn_timer <= 0:
                print("Giro derecha")
            turn_target = -TURN_MAX * TURN_SIGN
            turn_timer = TURN_HOLD
        elif key in (ord("S"), ord("s")):
            if not stopped:
                print("STOP: motores detenidos")
            stopped = True
        key = keyboard.getKey()

    # Si se pulsó S, detiene los motores y omite el control (el robot cae)
    if stopped:
        left.setVelocity(0.0)
        right.setVelocity(0.0)
        continue

    # Decrementa el temporizador del empujón hasta resetear el offset
    if push_timer > 0:
        push_timer -= dt
    else:
        push_offset = 0.0

    # Actualiza el temporizador de giro y suaviza el comando de salida
    if turn_timer > 0:
        turn_timer -= dt
    else:
        turn_target = 0.0
    turn_cmd += (turn_target - turn_cmd) * TURN_FILTER

    # Calcula y filtra la velocidad de avance de las ruedas
    if prev_x is None:
        prev_x = x
    dx_raw = (x - prev_x) / dt
    prev_x = x
    dx_f = (1 - X_FILTER) * dx_f + X_FILTER * dx_raw

    # Lazo externo: define la inclinación deseada saturada y suma empujones
    outer = OUTER_SIGN * (KV * dx_f)
    outer = max(-MAX_LEAN, min(MAX_LEAN, outer))
    target = push_offset + outer

    # Lazo interno: calcula derivada filtrada de pitch y aplica ley PD para balancear
    if prev_pitch is None:
        prev_pitch = pitch
    dpitch_raw = (pitch - prev_pitch) / dt
    prev_pitch = pitch
    dpitch_f = (1 - D_FILTER) * dpitch_f + D_FILTER * dpitch_raw

    error = pitch - target
    speed = SIGN * (KP * error + KD * dpitch_f)
    speed = max(-MAX_SPEED, min(MAX_SPEED, speed))

    # Combina balance y giro diferencial saturando la velocidad de cada rueda
    izq = max(-MAX_SPEED, min(MAX_SPEED, speed + turn_cmd))
    der = max(-MAX_SPEED, min(MAX_SPEED, speed - turn_cmd))
    left.setVelocity(izq)
    right.setVelocity(der)

    # Registra el estado del paso actual en el CSV
    sim_time += dt
    writer.writerow([sim_time, pitch, target, error, speed, x])
    log_file.flush()

log_file.close()
