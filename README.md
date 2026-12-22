# Bootcamp de IA Bioinspirada: "Aprendizaje desde propiedades locales"

**Universidad Austral de Chile (UACh) & Centro Nacional de Inteligencia Artificial (CENIA)**  
Valdivia, Chile · 11, 12 y 13 de enero de 2027

Repositorio oficial de códigos del bootcamp. El material se liberará de forma progresiva según cada etapa del programa:

- **`00_fase0_intro/` (Disponible ahora):** Línea base mínima — Juego de la Vida de Conway clásico (`B3/S23`) acoplado a un vehículo evasor de obstáculos en una arena 2D.
- **Día 1 (Se libera en el taller):** Entorno modular editable por duplas y visualizaciones neurobiológicas.
- **Día 2 (Se libera en el taller):** Herramientas para restricciones biológicas locales y búsqueda evolutiva de condiciones iniciales.
- **Día 3 (Se libera en el taller):** Evaluador oficial de desempeño y corrida de benchmark.

---

## Antes de llegar (Fase 0)

El objetivo previo al bootcamp es dejar el entorno funcionando y explorar el simulador base (no necesitas programar reglas biológicas todavía). Tienes **dos caminos**:

1. **Opción A — Google Colab (en la nube, cero instalación):** ideal para probar en 1 minuto desde el navegador.
2. **Opción B — Instalación local (recomendada para el trabajo en Valdivia):** permite correr la interfaz interactiva fluida en tu computador.

---

## Opción A: Ejecutar en Google Colab (sin instalar nada)

Haz clic en el botón para abrir el cuaderno directamente en tu navegador:     [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/smadariagar/bootcamp-ia-bioinspirada-2027/blob/main/00_fase0_intro/Fase0_Explorar.ipynb)

Una vez abierto, presiona **Entorno de ejecución → Ejecutar todas** (o corre celda por celda con `Shift + Enter`). Si deseas guardar tus modificaciones, usa **Archivo → Guardar una copia en Drive**.

---

## Opción B: Instalación local paso a paso

### Paso 0: Herramientas recomendadas (una sola vez)

Para trabajar cómodo durante el bootcamp recomendamos:

- **Editor de código:** [Visual Studio Code (VS Code)](https://code.visualstudio.com/) con la extensión oficial de **Python** (si ya usas PyCharm, Spyder, Cursor, Neovim u otro editor que prefieras, funciona exactamente igual).
- **Git** (para clonar el repositorio y recibir actualizaciones con `git pull`). *Si prefieres no instalar Git, abajo tienes la opción de descarga directa en `.zip`.*
- **Miniconda** (gestor ligero de entornos de Python que instala todo sin conflictos de versiones). *Si prefieres no usar Conda, abajo tienes la alternativa con Python estándar (`venv` + `pip`).*

#### Cómo instalar Git y Miniconda según tu sistema operativo

<details>
<summary><b>Windows (10 / 11)</b></summary>

1. **Git:** Descarga el instalador desde [git-scm.com/download/win](https://git-scm.com/download/win) (o en PowerShell ejecuta `winget install --id Git.Git -e`) y deja las opciones por defecto.
2. **Miniconda:** Descarga el instalador `.exe` desde [docs.anaconda.com/miniconda](https://docs.anaconda.com/miniconda/) (o en PowerShell ejecuta `winget install --id Anaconda.Miniconda3 -e`).
3. **Importante en Windows:** Para los pasos de Conda de más abajo, busca en el Menú Inicio y abre **"Anaconda Prompt (Miniconda3)"** en lugar de PowerShell normal (evita errores de PATH y permisos de scripts).

</details>

<details>
<summary><b>macOS (Apple Silicon M1/M2/M3/M4 e Intel)</b></summary>

1. **Git:** Abre la app **Terminal** y ejecuta:
   ```bash
   xcode-select --install
   ```
   *(O con Homebrew: `brew install git`)*
2. **Miniconda:** Descarga el instalador gráfico `.pkg` correspondiente a tu chip (Apple Silicon o Intel) desde [docs.anaconda.com/miniconda](https://docs.anaconda.com/miniconda/), o instálalo con Homebrew:
   ```bash
   brew install --cask miniconda
   conda init zsh
   ```
   Luego cierra y vuelve a abrir la Terminal.

</details>

<details>
<summary><b>Linux</b></summary>

#### 1. Instalar Git según tu distribución

* **Ubuntu / Debian:**
  ```bash
  sudo apt update
  sudo apt install -y git curl
  ```

* **Fedora:**
  ```bash
  sudo dnf install -y git curl
  ```

* **Arch Linux:**
  ```bash
  sudo pacman -S --needed git curl
  ```

#### 2. Instalar Miniconda (igual para todas las distribuciones)

```bash
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
```

Acepta inicializar Conda al final de la instalación y luego cierra y vuelve a abrir tu terminal (o ejecuta `source ~/.bashrc` / `source ~/.zshrc`).

</details>

---

### Paso 1: Descargar el repositorio

#### Camino 1 — Con Git (recomendado)
Abre tu terminal (en Windows: **Anaconda Prompt** o **Git Bash**), ve a la carpeta donde quieras guardar el proyecto y ejecuta:

```bash
git clone https://github.com/smadariagar/bootcamp-ia-bioinspirada-2027.git
cd bootcamp-ia-bioinspirada-2027
```

> **¿Cómo recibiré los códigos de los Días 1, 2 y 3?** Solo deberás entrar a esta carpeta y ejecutar `git pull`.  
> **¿Puedo hacer `git push` a este repo?** No, este repositorio es de solo lectura para los participantes. Durante el bootcamp, si tu dupla quiere guardar sus avances en su propio GitHub, hagan clic en el botón **Fork** (arriba a la derecha en GitHub) y clonen su copia personal.

#### Camino 2 — Sin Git (descarga directa en ZIP)
1. En la página principal de este repositorio en GitHub, haz clic en el botón verde **`<> Code` → `Download ZIP`**.
2. Descomprime el archivo en tu computador.
3. Abre una terminal y entra a la carpeta descomprimida (donde se encuentra el archivo `environment.yml`):
   ```bash
   cd ruta/hacia/bootcamp-ia-bioinspirada-2027-main
   ```

---

### Paso 2: Crear y activar el entorno de Python

Asegúrate de estar **dentro de la carpeta raíz del repositorio** (la que contiene los archivos `environment.yml` y `requirements.txt`). Puedes verificarlo ejecutando `ls` (macOS/Linux) o `dir` (Windows).

#### Método recomendado: con Conda / Miniconda
Crea el entorno exacto del bootcamp (Python 3.11 + `numpy` + `matplotlib` + `tk` + `jupyter`):

```bash
conda env create -f environment.yml
conda activate bootcamp-bioia
```
*(Verás que el inicio de tu terminal cambia a `(bootcamp-bioia)`.)*

#### Alternativa sin Conda: con `venv` + `pip` (Python 3.10 – 3.12)

Si ya tienes Python instalado y prefieres no usar Conda:

1. **Asegúrate de tener `tkinter` y `venv` (solo en Linux/macOS si faltaran):**
   * **Ubuntu / Debian:** `sudo apt install -y python3-venv python3-tk`
   * **Fedora:** `sudo dnf install -y python3-tkinter`
   * **Arch Linux:** `sudo pacman -S --needed python tk`
   * **macOS (si instalaste Python con Homebrew):** `brew install python-tk@3.11`
   * **Windows:** ya viene incluido con el instalador oficial de [python.org](https://www.python.org/downloads/) *(marca la casilla **"Add python.exe to PATH"** al instalar)*.

2. **Crea el entorno virtual e instala las librerías:**

   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt
     ```
   * **Windows (Símbolo del sistema / CMD):**
     ```cmd
     python -m venv .venv
     .venv\Scripts\activate
     pip install -r requirements.txt
     ```
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     pip install -r requirements.txt
     ```
     *(Si PowerShell bloquea la activación por políticas de seguridad, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y reintenta).*

---

### Paso 3: Ejecutar el simulador base

Con tu entorno activado (`(bootcamp-bioia)` o `(.venv)`), entra a la carpeta de Fase 0 y corre el simulador:

```bash
cd 00_fase0_intro
python conway_base.py
```

Se abrirá la ventana interactiva con la arena 2D, la grilla de Conway 40×40 y el gráfico de actividad en vivo.

* **Modo rápido por consola (sin ventana gráfica):**
  ```bash
  python conway_base.py --headless 2000
  ```
  *(También acepta opciones como `--wiring contra`, `--obs-size 3`, `--seed-frac 0.4` o `--no-feedback`.)*
* **Ejecutar el cuaderno localmente (Jupyter / VS Code):**
  * Desde terminal: ejecuta `jupyter notebook Fase0_Explorar.ipynb`.
  * Desde **VS Code**: abre la carpeta `bootcamp-ia-bioinspirada-2027`, presiona `Ctrl + Shift + P` (macOS: `Cmd + Shift + P`), busca **`Python: Select Interpreter`** y elige **`bootcamp-bioia`** (o `.venv`). Al abrir `Fase0_Explorar.ipynb`, selecciona también **`bootcamp-bioia`** en el botón **Select Kernel** (esquina superior derecha del cuaderno).

---

## Mini-experimentos sugeridos para la Fase 0

Una vez que tengas el simulador corriendo, prueba estos 3 experimentos breves y anota tus observaciones para el Día 1:

1. **Cableado de Braitenberg y obstáculos:** alterna entre *Ipsilateral (evita)* y *Contralateral (embiste)*, prueba cambiar el tamaño de los obstáculos (`Tam. Obst.`) y observa cómo los rayos sensores inyectan actividad naranja en las zonas azules.
2. **Densidad inicial y viabilidad:** varía el porcentaje inicial de celdas activas (`5%`, `30%`, `75%`) y observa si la regla clásica `B3/S23` logra sostener actividad o tiende a extinguirse/estancarse.
3. **Lazo abierto vs. cerrado:** apaga el botón *Input Sensorial* para distinguir la dinámica espontánea de Conway de la respuesta gatillada por el entorno.

---

## Cómo funciona el simulador (reglas y guía visual)

El simulador acopla en **lazo cerrado** un vehículo 2D con una grilla de **40×40 celdas** (1.600 unidades) que evoluciona según el Juego de la Vida clásico de Conway:

$$\text{Entorno 2D} \longrightarrow \text{7 sensores de distancia} \longrightarrow \text{Grilla de Conway (B3/S23)} \longrightarrow \text{Zonas motoras} \longrightarrow \text{Movimiento del vehículo}$$

### 1. Reglas del Juego de la Vida (`B3/S23`)

Cada celda de la grilla tiene solo dos estados —**muerta (`0`)** o **viva (`1`)**— y en cada paso actualiza su estado mirando únicamente a sus **8 vecinos inmediatos** (vecindario de Moore). La notación **`B3/S23`** (*Birth / Survival*) resume las dos reglas clásicas:

- **`B3` (Nacimiento):** una celda muerta (`0`) **nace** (pasa a `1`) si tiene exactamente **3** vecinos vivos.
- **`S23` (Supervivencia):** una celda viva (`1`) **sobrevive** si tiene **2 o 3** vecinos vivos. Con menos de 2 (soledad) o más de 3 (sobrepoblación), **muere** (pasa a `0`).

### 2. Mapa visual de la grilla 40×40

El fondo coloreado de la grilla muestra dónde entran las señales de los sensores y desde dónde se leen las salidas que mueven las ruedas:

| Color en la grilla | Qué representa | Función en el vehículo |
| :--- | :--- | :--- |
| **Fondo café / naranja oscuro** *(cuadrante superior derecho)* | **Zona motora derecha (`f1`)** | El porcentaje de celdas activas aquí define la velocidad de la **rueda derecha**. |
| **Fondo verde oscuro** *(cuadrante inferior izquierdo)* | **Zona motora izquierda (`f2`)** | El porcentaje de celdas activas aquí define la velocidad de la **rueda izquierda**. |
| **Zonas y óvalos de fondo azul** | **Áreas de entrada sensorial** | Reciben las señales de los **7 rayos sensores** del vehículo (`+30°, +45°, +90°` en la franja derecha; `-30°, -45°, -90°` en la franja izquierda; y el sensor frontal `0°` en los dos óvalos centrales). |
| **Fondo negro** | **Espacio libre de la grilla** | No recibe sensores ni mueve ruedas directamente, pero permite propagar patrones de Conway. |
| **Cuadrados verdes brillantes** | **Celdas vivas (`1`)** | Celdas que nacieron o sobrevivieron por la dinámica interna de Conway (`B3/S23`). |
| **Cuadrados naranjas brillantes** | **Estímulo sensorial inyectado** | Celdas encendidas en ese paso porque un rayo detectó un obstáculo o borde cercano. Solo aparecen dentro de las zonas azules, con probabilidad proporcional a la cercanía (topada en `45%` para evitar muerte instantánea por sobrepoblación). |

### 3. Vehículo, sensores y cableado de Braitenberg

- **Arena cuadrada (`1000×1000`):** poblada de obstáculos configurables (cruces, diagonales, cuadrados y puntos) cuyo tamaño puede ajustarse con la barra **`Tam. Obst.` (`1x` a `5x`)**.
- **7 rayos sensitivos:** proyectan hasta `160` unidades de alcance (`0°`, `±30°`, `±45°`, `±90°`). Se vuelven más brillantes cuando un obstáculo está cerca y puedes mostrarlos u ocultarlos visualmente con el botón **`Rayos: ON / OFF`** sin afectar el sensado real.
- **Cableado:**
  - **Ipsilateral (evita):** cuando aumenta la actividad en un lado (`f1` o `f2`), el vehículo gira en sentido contrario para esquivar el obstáculo.
  - **Contralateral (embiste):** invierte el giro y hace que el vehículo vire hacia el obstáculo detectado.

---