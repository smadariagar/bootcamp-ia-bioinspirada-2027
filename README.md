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

Haz clic en el botón para abrir el cuaderno directamente en tu navegador:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/smadariagar/bootcamp-ia-bioinspirada-2027/blob/main/00_fase0_intro/Fase0_Explorar.ipynb)

Una vez abierto, presiona **Entorno de ejecución → Ejecutar todas** (o corre celda por celda con `Shift + Enter`). Si deseas guardar tus modificaciones, usa **Archivo → Guardar una copia en Drive**.

---

## Opción B: Instalación local paso a paso

### Paso 0: Herramientas recomendadas (una sola vez)

Para trabajar cómodo durante el bootcamp recomendamos:

* **Editor de código:** [Visual Studio Code (VS Code)](https://code.visualstudio.com/) con la extensión oficial de **Python** (si ya usas PyCharm, Spyder, Cursor, Neovim u otro editor que prefieras, funciona exactamente igual).
* **Git** (para clonar el repositorio y recibir actualizaciones con `git pull`). *Si prefieres no instalar Git, abajo tienes la opción de descarga directa en `.zip`.*
* **Miniconda** (gestor ligero de entornos de Python que instala todo sin conflictos de versiones). *Si prefieres no usar Conda, abajo tienes la alternativa con Python estándar (`venv` + `pip`).*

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
<summary><b>Linux — Ubuntu / Debian</b></summary>

1. **Git:**
   ```bash
   sudo apt update
   sudo apt install -y git curl
   ```
2. **Miniconda:**
   ```bash
   curl -O [https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh](https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh)
   bash Miniconda3-latest-Linux-x86_64.sh
   ```
   Acepta inicializar Conda al final de la instalación, luego cierra y vuelve a abrir tu terminal (o ejecuta `source ~/.bashrc`).

</details>

<details>
<summary><b>Linux — Fedora</b></summary>

1. **Git:**
   ```bash
   sudo dnf install -y git curl
   ```
2. **Miniconda:**
   ```bash
   curl -O [https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh](https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh)
   bash Miniconda3-latest-Linux-x86_64.sh
   ```
   Acepta inicializar Conda al final de la instalación, luego cierra y vuelve a abrir tu terminal (o ejecuta `source ~/.bashrc`).

</details>

<details>
<summary><b>Linux — Arch Linux (y derivados: Garuda, Manjaro, EndeavourOS)</b></summary>

1. **Git:**
   ```bash
   sudo pacman -S --needed git curl
   ```
2. **Miniconda:** Puedes instalarlo con el script oficial (recomendado para evitar conflictos con el Python del sistema):
   ```bash
   curl -O [https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh](https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh)
   bash Miniconda3-latest-Linux-x86_64.sh
   ```
   Acepta inicializar Conda al final y reinicia tu terminal (o ejecuta `source ~/.bashrc` / `source ~/.zshrc`). *(Alternativamente, existe el paquete `miniconda3` en AUR).*

</details>

---

### Paso 1: Descargar el repositorio

#### Camino 1 — Con Git (recomendado)
Abre tu terminal (en Windows: **Anaconda Prompt** o **Git Bash**), ve a la carpeta donde quieras guardar el proyecto y ejecuta:

```bash
git clone [https://github.com/smadariagar/bootcamp-ia-bioinspirada-2027.git](https://github.com/smadariagar/bootcamp-ia-bioinspirada-2027.git)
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
* **Ejecutar el cuaderno localmente (Jupyter / VS Code):**
  * Desde terminal: ejecuta `jupyter notebook Fase0_Explorar.ipynb`.
  * Desde **VS Code**: abre la carpeta `bootcamp-ia-bioinspirada-2027`, presiona `Ctrl + Shift + P` (macOS: `Cmd + Shift + P`), busca **`Python: Select Interpreter`** y elige **`bootcamp-bioia`** (o `.venv`). Luego puedes correr `conway_base.py` con el botón ▶ o abrir `Fase0_Explorar.ipynb` directamente.

---

## Mini-experimentos sugeridos para la Fase 0

Una vez que tengas el simulador corriendo, prueba estos 3 experimentos breves y anota tus observaciones para el Día 1:

1. **Cableado de Braitenberg:** alterna entre *Ipsilateral (evita)* y *Contralateral (embiste)* y observa cómo cambia la reacción del vehículo frente a los obstáculos.
2. **Densidad inicial y viabilidad:** varía el porcentaje inicial de celdas activas (`5%`, `30%`, `75%`) y observa si la regla clásica `B3/S23` logra sostener actividad o tiende a extinguirse/estancarse.
3. **Lazo abierto vs. cerrado:** apaga el botón *Input Sensorial* para distinguir la dinámica espontánea de Conway de la respuesta gatillada por el entorno.