# Robot Balancín en Webots

Simulación de un robot de dos ruedas que se mantiene en equilibrio sobre sus ruedas (tipo "segway"), programado en Python dentro de Webots. Incluye un control PD interno para el balance, un control externo de centrado por velocidad, control manual con el teclado, calibración y scripts para analizar la telemetría.

## Estructura del proyecto

```
Balancin/
├── worlds/
│   └── balancin.wbt               # Mundo de Webots (escenario y robot)      
└── controllers/
    ├── calibracion/
    │   └── calibracion.py         # Controlador para calibrar el robot
    └── p_control/
        ├── p_control.py           # Controlador principal de balance
        ├── analisis.py            # Análisis de la telemetría
        ├── telemetry_analysis.py  # Análisis adicional de telemetría
        ├── balance_log.csv        # Registro generado por la simulación
        └── balance_log.png        # Gráfica generada a partir del registro
```

## Requisitos

### Software

| Programa | Versión recomendada | Para qué sirve |
|---|---|---|
| Webots | La usada en el proyecto (R2023b o superior) | Simulador del robot |
| Python | 3.10 o superior (el proyecto se probó con 3.15.2) | Ejecutar controladores y análisis |
| Visual Studio Code | Cualquiera reciente | Editar el código (opcional) |
| Git | Cualquiera reciente | Subir el proyecto a GitHub (opcional) |

### Librerías de Python

Los controladores usan únicamente el módulo `controller` de Webots y la librería estándar (`csv`). Los scripts de análisis necesitan:

- `numpy`
- `pandas`
- `matplotlib`

Se instalan con:

```cmd
pip install numpy pandas matplotlib
```

## Instalación paso a paso

### 1. Instalar Webots

Descarga Webots desde https://cyberbotics.com e instálalo con las opciones por defecto.

### 2. Instalar Python

1. Descarga Python desde https://www.python.org/downloads/
2. Durante la instalación, marca la casilla **"Add python.exe to PATH"**.
3. Comprueba la instalación abriendo `cmd` y escribiendo:

```cmd
python --version
```

Si no funciona, prueba con:

```cmd
py --version
```


## Cómo usar el proyecto

### Paso 1: Abrir el mundo

1. Abre Webots.
2. Ve a **File > Open World** y selecciona `balancin_rectangulo.wbt`.

### Paso 2: Calibrar el robot (opcional, recomendado la primera vez)

1. En el árbol de nodos de Webots, selecciona el nodo **Robot**.
2. En el campo **controller**, escribe `calibracion`.
3. Pulsa el botón de ejecutar (▶) y observa la consola de Webots.
4. Anota los valores que el script muestre, porque sirven para ajustar las constantes de `p_control.py`.

### Paso 3: Ejecutar el control de balance

1. Selecciona el nodo **Robot**.
2. En el campo **controller**, escribe `p_control`.
3. Pulsa ▶ para iniciar la simulación.
4. El robot intentará mantenerse en equilibrio por sí solo.

### Paso 4: Controlar el robot con el teclado

Haz clic en la ventana 3D de Webots para que reciba las teclas. Según el código de `p_control.py`:

| Tecla | Acción |
|---|---|
| Flecha arriba | Empujón hacia adelante (inclinación temporal) |
| Flecha abajo | Empujón hacia atrás |
| Flecha izquierda | Giro a la izquierda |
| Flecha derecha | Giro a la derecha |

### Paso 5: Ajustar los parámetros

Todas las constantes están al inicio de `controllers/p_control/p_control.py`:

| Constante | Valor actual | Descripción |
|---|---|---|
| `TIME_STEP` | 8 | Paso de simulación en ms (125 Hz) |
| `KP` | 100 | Ganancia proporcional del balance |
| `KD` | 1 | Ganancia derivativa del balance |
| `D_FILTER` | 0.2 | Suavizado de la velocidad angular |
| `MAX_SPEED` | 100.0 | Límite de velocidad de las ruedas (rad/s) |
| `KV` | 0.029 | Ganancia del lazo externo de centrado |
| `MAX_LEAN` | 0.07 | Inclinación máxima que puede pedir el lazo externo (rad) |
| `X_FILTER` | 0.101 | Suavizado de la velocidad de ruedas |
| `PUSH_LEAN` | 0.08 | Inclinación del empujón (rad) |
| `PUSH_TIME` | 0.5 | Duración del empujón (s) |
| `TURN_MAX` | 6.0 | Diferencial máximo de velocidad para girar (rad/s) |
| `TURN_HOLD` | 0.3 | Tiempo que se mantiene el giro tras soltar la tecla (s) |
| `TURN_FILTER` | 0.05 | Suavizado del comando de giro |

Para probar cambios: modifica una constante, guarda el archivo y vuelve a pulsar ▶ en Webots. Cambia un valor a la vez para ver su efecto.

### Paso 6: Generar y analizar la telemetría

Al ejecutar la simulación, `p_control.py` guarda los datos en `balance_log.csv`. Para analizarlos:

1. Abre `cmd` y ve a la carpeta de los scripts:

```cmd
cd ruta\a\Balancin\controllers\p_control
```

2. Ejecuta el análisis:

```cmd
python analisis.py
```

3. Para el análisis adicional de telemetría:

```cmd
python telemetry_analysis.py
```

Los scripts leen `balance_log.csv` y generan gráficas como `balance_log.png`. Si el CSV no existe, primero ejecuta la simulación con el controlador `p_control`.

> Si ejecutas el análisis desde otra carpeta y da error de archivo no encontrado, usa la ruta completa al CSV o cambia a la carpeta `p_control` antes de ejecutar.

## Solución de problemas

| Problema | Solución |
|---|---|
| `python` no se reconoce en cmd | Reinstala Python marcando "Add to PATH" o usa `py` |
| `ModuleNotFoundError: No module named 'controller'` | Ejecuta el controlador desde Webots, no directamente con Python |
| `ModuleNotFoundError: No module named 'pandas'` | Ejecuta `pip install numpy pandas matplotlib` en el intérprete correcto |
| El robot se cae inmediatamente | Revisa que `TIME_STEP` coincida con el `basicTimeStep` del mundo y ajusta `KP` / `KD` |
| El robot se mueve sin control al girar | Reduce `TURN_MAX` o aumenta `TURN_FILTER` |
| No se generan `balance_log.csv` | Verifica que el controlador del nodo Robot sea `p_control` y que la simulación haya corrido |
