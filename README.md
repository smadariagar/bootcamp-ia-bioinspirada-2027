# Bootcamp de IA Bioinspirada: "Aprendizaje desde propiedades locales"

**Universidad Austral de Chile (UACh) & Centro Nacional de Inteligencia Artificial (CENIA)**  
Valdivia, Chile · 11, 12 y 13 de enero de 2027

Repositorio oficial de códigos del bootcamp. El material se liberará de forma progresiva:

- **`00_fase0_intro/` (Disponible ahora):** Línea base mínima — Juego de la Vida de Conway clásico (`B3/S23`) acoplado a un vehículo evasor de obstáculos en una arena 2D.
- **Día 1 (Se libera en el taller):** Entorno modular editable por duplas y visualizaciones neurobiológicas.
- **Día 2 (Se libera en el taller):** Herramientas para restricciones biológicas locales y búsqueda evolutiva de condiciones iniciales.
- **Día 3 (Se libera en el taller):** Evaluador oficial de desempeño y corrida de benchmark.

**Acceso rápido:** [Opción A: Google Colab](#opción-a-google-colab-sin-instalar-nada) · [Opción B: Instalación local](#opción-b-instalación-local-recomendada-para-valdivia) · [Cómo funciona el simulador](#cómo-funciona-el-simulador-reglas-y-guía-visual) · [Mini-experimentos](#mini-experimentos-sugeridos-para-la-fase-0)

---

## Antes de llegar (Fase 0)

El objetivo previo al bootcamp es dejar el simulador funcionando y explorar su comportamiento base (no necesitas programar reglas biológicas todavía). Elige una de las dos opciones:

| Opción | Ideal para... | Requiere instalar algo |
| :--- | :--- | :---: |
| **[Opción A — Google Colab](#opción-a-google-colab-sin-instalar-nada)** | Probar rápido desde el navegador en 1 minuto. | No |
| **[Opción B — Instalación local](#opción-b-instalación-local-recomendada-para-valdivia)** | Trabajar cómodo y fluido durante los 3 días en Valdivia. | Sí (una sola vez) |

---

## Opción A: Google Colab (sin instalar nada)

1. Haz clic en el botón para abrir el cuaderno directamente en tu navegador:

   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/smadariagar/bootcamp-ia-bioinspirada-2027/blob/main/00_fase0_intro/Fase0_Explorar.ipynb)

2. Ejecuta las celdas **en orden desde arriba hacia abajo** usando `Shift + Enter` (o en el menú superior: **Entorno de ejecución → Ejecutar todas**).
   > [!NOTE]
   > **Es normal que al ejecutar los dos primeros bloques de código no veas gráficos ni animaciones.** Las **Celdas 1 y 2** son solo de preparación: cargan el simulador y definen las funciones necesarias para correr los experimentos. Las simulaciones y resultados visuales aparecen recién a partir del **Experimento 1** (bloque 3 en adelante).
3. Explora los 3 experimentos cambiando los parámetros indicados en cada celda.

> [!WARNING]
> Google Colab borra el entorno temporal al cerrar la pestaña o tras inactividad. Si modificas el cuaderno y quieres conservar tus cambios, ve a **Archivo → Guardar una copia en Drive**.

---

## Opción B: Instalación local (recomendada para Valdivia)

Sigue estos **4 pasos en orden** (camino recomendado con **Git + Miniconda**). Si prefieres no instalar Git o usar `venv + pip` en lugar de Conda, revisa la sección de [alternativas](#alternativas-y-solución-de-problemas) más abajo.

> [!TIP]
> **Editor recomendado:** [Visual Studio Code (VS Code)](https://code.visualstudio.com/) con la extensión oficial de **Python** (puedes usar PyCharm, Spyder, Cursor, Neovim u otro editor si ya te acomoda más).

### Paso 1: Instalar Git y Miniconda *(solo si aún no los tienes)*

Si ya tienes ambos instalados, salta directo al **Paso 2**.

<details>
<summary><b>Windows (10 / 11)</b></summary>

1. **Git:** Descarga el instalador desde [git-scm.com/download/win](https://git-scm.com/download/win) (o ejecuta `winget install --id Git.Git -e` en PowerShell) dejando las opciones por defecto.
2. **Miniconda:** Descarga el instalador `.exe` desde [docs.anaconda.com/miniconda](https://docs.anaconda.com/miniconda/) (o ejecuta `winget install --id Anaconda.Miniconda3 -e` en PowerShell).
3. Para los pasos siguientes, busca en el Menú Inicio y abre **"Anaconda Prompt (Miniconda3)"**.

</details>

<details>
<summary><b>macOS (Apple Silicon M1/M2/M3/M4 e Intel)</b></summary>

1. **Git:** Abre **Terminal** y ejecuta:
   ```bash
   xcode-select --install
   ```
   *(O con Homebrew: `brew install git`)*
2. **Miniconda:** Descarga el instalador gráfico `.pkg` para tu chip desde [docs.anaconda.com/miniconda](https://docs.anaconda.com/miniconda/), o instálalo con Homebrew:
   ```bash
   brew install --cask miniconda
   conda init zsh
   ```
3. Cierra y vuelve a abrir la Terminal.

</details>

<details>
<summary><b>Linux (Ubuntu / Debian, Fedora, Arch Linux)</b></summary>

1. **Instalar Git según tu distribución:**
   * **Ubuntu / Debian:**
     ```bash
     sudo apt update && sudo apt install -y git curl
     ```
   * **Fedora:**
     ```bash
     sudo dnf install -y git curl
     ```
   * **Arch Linux:**
     ```bash
     sudo pacman -S --needed git curl
     ```
2. **Instalar Miniconda (igual para todas las distribuciones):**
   ```bash
   curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
   bash Miniconda3-latest-Linux-x86_64.sh
   ```
   Acepta inicializar Conda al final y reinicia tu terminal (o ejecuta `source ~/.bashrc` / `source ~/.zshrc`).

</details>

---

### Paso 2: Clonar el repositorio y entrar a la carpeta

Abre tu terminal *(en Windows usa **Anaconda Prompt**)*, ve a la carpeta donde guardas tus proyectos y ejecuta:

```bash
git clone https://github.com/smadariagar/bootcamp-ia-bioinspirada-2027.git
cd bootcamp-ia-bioinspirada-2027
```

> [!NOTE]
> Este repositorio es de solo lectura: cuando liberemos los códigos de los Días 1, 2 y 3, solo deberás ejecutar `git pull` dentro de esta carpeta. Si durante el bootcamp tu dupla quiere guardar sus propios cambios en GitHub, hagan clic en **Fork** (arriba a la derecha) y clonen su copia personal.

---

### Paso 3: Crear y activar el entorno de Python

> [!IMPORTANT]
> Ejecuta estos comandos **desde la carpeta raíz del repositorio** (`bootcamp-ia-bioinspirada-2027/`), donde se encuentra el archivo `environment.yml`.

```bash
conda env create -f environment.yml
conda activate bootcamp-bioia
```

Cuando el entorno esté activo, verás `(bootcamp-bioia)` al inicio de la línea de tu terminal.

---

### Paso 4: Ejecutar el simulador base

Con `(bootcamp-bioia)` activo, entra a la carpeta de Fase 0 y ejecuta el simulador:

```bash
cd 00_fase0_intro
python conway_base.py
```

Se abrirá la ventana interactiva con la arena 2D, la grilla de Conway 40×40 y el gráfico de actividad en vivo.

* **Modo rápido por consola (sin ventana gráfica):**
  ```bash
  python conway_base.py --headless 2000
  ```
  *(Opciones disponibles: `--wiring contra`, `--obs-size 3`, `--seed-frac 0.4`, `--no-feedback`.)*
* **Abrir el cuaderno localmente:**
  ```bash
  jupyter notebook Fase0_Explorar.ipynb
  ```

---

### Alternativas y solución de problemas

<details>
<summary><b>Descargar sin Git (archivo ZIP)</b></summary>

1. En GitHub, haz clic en el botón verde **`<> Code` → `Download ZIP`**.
2. Descomprime el archivo en tu computador.
3. Abre una terminal (en Windows: **Anaconda Prompt**) y entra a la carpeta descomprimida donde está `environment.yml`:
   ```bash
   cd ruta/hacia/bootcamp-ia-bioinspirada-2027-main
   ```
4. Continúa desde el **Paso 3**.

</details>

<details>
<summary><b>Instalar sin Conda (usando Python 3.10–3.12 con <code>venv</code> + <code>pip</code>)</b></summary>

1. **Asegúrate de tener `tkinter` y `venv` instalados:**
   * **Ubuntu / Debian:** `sudo apt install -y python3-venv python3-tk`
   * **Fedora:** `sudo dnf install -y python3-tkinter`
   * **Arch Linux:** `sudo pacman -S --needed python tk`
   * **macOS (con Homebrew):** `brew install python-tk@3.11`
   * **Windows:** ya viene incluido en el instalador oficial de [python.org](https://www.python.org/downloads/) *(marca **"Add python.exe to PATH"** al instalar)*.

2. **Desde la carpeta raíz del repositorio, crea el entorno e instala las dependencias:**
   * **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     pip install -r requirements.txt
     ```
   * **Windows (CMD):**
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
     *(Si PowerShell bloquea la activación, ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y reintenta).*

3. Continúa con el **Paso 4**.

</details>

<details>
<summary><b>Ejecutar desde VS Code (y evitar <code>ModuleNotFoundError</code>)</b></summary>

1. Abre la carpeta `bootcamp-ia-bioinspirada-2027` en VS Code.
2. Presiona `Ctrl + Shift + P` (macOS: `Cmd + Shift + P`), busca **`Python: Select Interpreter`** y elige **`bootcamp-bioia`** (o `.venv`).
3. Si abres `Fase0_Explorar.ipynb`, haz clic en **Select Kernel** (esquina superior derecha del cuaderno) y elige también **`bootcamp-bioia`**. Si aparece `ModuleNotFoundError: No module named 'matplotlib'`, casi siempre se debe a que el notebook está usando otro intérprete de Python.

</details>

<details>
<summary><b>Si ya habías creado el entorno antes y te falta algún paquete</b></summary>

Desde la carpeta raíz del repositorio, actualiza el entorno ejecutando:
```bash
conda env update -f environment.yml --prune
```

</details>

---

## Cómo funciona el simulador (reglas y guía visual)

El simulador acopla en **lazo cerrado** un vehículo 2D con una grilla de **40×40 celdas** (1.600 unidades) que evoluciona según el Juego de la Vida clásico de Conway:

$$\text{Entorno 2D} \longrightarrow \text{7 sensores de distancia} \longrightarrow \text{Grilla de Conway (B3/S23)} \longrightarrow \text{Zonas motoras} \longrightarrow \text{Movimiento del vehículo}$$

### 1. Reglas del Juego de la Vida (`B3/S23`)

Cada celda tiene dos estados —**muerta (`0`)** o **viva (`1`)**— y se actualiza mirando únicamente sus **8 vecinos inmediatos** (vecindario de Moore):

- **`B3` (Nacimiento):** una celda muerta (`0`) **nace** (pasa a `1`) si tiene exactamente **3** vecinos vivos.
- **`S23` (Supervivencia):** una celda viva (`1`) **sobrevive** si tiene **2 o 3** vecinos vivos. Con menos de 2 (soledad) o más de 3 (sobrepoblación), **muere** (pasa a `0`).

### 2. Mapa visual de la grilla 40×40

| Color en la grilla | Qué representa | Función en el vehículo |
| :--- | :--- | :--- |
| **Fondo café / naranja oscuro** *(cuadrante sup. derecho)* | **Zona motora derecha (`f1`)** | El porcentaje de celdas activas aquí define la velocidad de la **rueda derecha**. |
| **Fondo verde oscuro** *(cuadrante inf. izquierdo)* | **Zona motora izquierda (`f2`)** | El porcentaje de celdas activas aquí define la velocidad de la **rueda izquierda**. |
| **Zonas y óvalos de fondo azul** | **Áreas de entrada sensorial** | Reciben los **7 rayos sensores** (`+30°, +45°, +90°` a la derecha; `-30°, -45°, -90°` a la izquierda; frontal `0°` en los dos óvalos centrales). |
| **Fondo negro** | **Espacio libre de la grilla** | No recibe sensores ni mueve ruedas directamente, pero permite propagar patrones de Conway. |
| **Cuadrados verdes brillantes** | **Celdas vivas (`1`)** | Celdas que nacieron o sobrevivieron por la dinámica interna de Conway (`B3/S23`). |
| **Cuadrados naranjas brillantes** | **Estímulo sensorial inyectado** | Celdas encendidas en ese paso porque un rayo detectó un obstáculo o borde cercano. Solo aparecen dentro de las zonas azules, con probabilidad proporcional a la cercanía (topada en `45%` para evitar muerte instantánea por sobrepoblación). |

### 3. Vehículo, sensores y cableado de Braitenberg

- **Arena cuadrada (`1000×1000`):** obstáculos configurables (cruces, diagonales, cuadrados y puntos) cuyo tamaño puedes cambiar con **`Tam. Obst.` (`1x` a `5x`)**.
- **7 rayos sensitivos:** alcance de `160` unidades (`0°`, `±30°`, `±45°`, `±90°`). Puedes ocultarlos o mostrarlos visualmente con **`Rayos: ON / OFF`** sin apagar el sensado real.
- **Cableado:**
  - **Ipsilateral (evita):** más actividad en un lado hace girar el vehículo en sentido contrario para esquivar el obstáculo.
  - **Contralateral (embiste):** invierte el giro y hace que el vehículo vire hacia el obstáculo detectado.

---

## Mini-experimentos sugeridos para la Fase 0

Con el simulador ya corriendo y sabiendo qué significa cada zona, prueba estos 3 experimentos breves:

1. **Cableado de Braitenberg y obstáculos:** alterna entre *Ipsilateral (evita)* y *Contralateral (embiste)*, cambia el tamaño de los obstáculos (`Tam. Obst.`) y observa cómo los rayos sensores inyectan actividad naranja en las zonas azules.
2. **Densidad inicial y viabilidad:** varía el porcentaje inicial de celdas activas (`5%`, `30%`, `75%`) y observa si la regla clásica `B3/S23` logra sostener actividad o tiende a extinguirse/estancarse.
3. **Lazo abierto vs. cerrado:** apaga el botón *Input Sensorial* para distinguir la dinámica espontánea de Conway de la respuesta gatillada por el entorno.