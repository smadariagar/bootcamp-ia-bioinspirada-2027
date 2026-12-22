#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BOOTCAMP DE IA BIOINSPIRADA: "Aprendizaje desde propiedades locales"
Fase 0 — Línea base mínima: Juego de la Vida de Conway (B3/S23) + Vehículo 2D
==============================================================================
Ejecución interactiva (GUI local):
    python conway_base.py

Ejecución rápida por consola (sin ventana):
    python conway_base.py --headless 5000
"""

import argparse
import math
import sys
import threading

import numpy as np


# =====================================================================
# 1. CONSTANTES DEL AUTÓMATA, SENSORES Y ARENA FÍSICA
# =====================================================================
N = 40                      # Grilla N x N (1.600 celdas homogéneas)
M = N * N

PLANE = 1000                # Arena cuadrada de 1000 x 1000 unidades
CAR_R = 10                  # Radio físico del vehículo
MAXR = 160                  # Alcance máximo de cada sensor de distancia
RAYSTEP = 1                 # Paso de trazado de rayos
CRASH_RESET = 6             # Choques consecutivos antes de reubicar al centro

# 7 sensores de distancia: frontal (0°), derecha (+30, +45, +90) e izquierda (-30, -45, -90)
SENSOR_ANGLES = [math.radians(d) for d in (0, 30, 45, 90, -30, -45, -90)]
NRAY = len(SENSOR_ANGLES)

# Coordenadas normalizadas de la grilla (rango [0, 30]) para ubicar parches sensoriales/motores
GRID_SPAN = 30.0
_sp = GRID_SPAN / (N - 1)
_gx, _gy = np.meshgrid(np.arange(N), np.arange(N))
PX = (_gx.astype(np.float64) * _sp).ravel()
PY = (_gy.astype(np.float64) * _sp).ravel()

# Elipses sensoriales: (centro_x, centro_y, indice_rayo, radio_x^2, radio_y^2)
SENSOR_ELLIPSES = [
    (26.0,  3.5, 1, 6.0, 15.0),  # +30° -> Zona Derecha
    (26.0,  7.5, 2, 6.0, 15.0),  # +45° -> Zona Derecha
    (26.0, 11.5, 3, 6.0, 15.0),  # +90° -> Zona Derecha
    ( 4.0, 18.5, 4, 6.0, 15.0),  # -30° -> Zona Izquierda
    ( 4.0, 22.5, 5, 6.0, 15.0),  # -45° -> Zona Izquierda
    ( 4.0, 26.5, 6, 6.0, 15.0),  # -90° -> Zona Izquierda
    (19.0,  7.5, 0, 6.0,  9.0),  #   0° -> Frontal (Zona Derecha)
    (11.0, 22.5, 0, 6.0,  9.0),  #   0° -> Frontal (Zona Izquierda)
]

HIST_LEN = 200              # Ventana de telemetría en vivo


def _round(x):
    return int(math.floor(x + 0.5))


# =====================================================================
# 2. SIMULADOR BASE (ENTORNO 2D + CONWAY CLÁSICO B3/S23 + BRAITENBERG)
# =====================================================================
class ConwayBaseSim:
    """Acopla el Juego de la Vida clásico (B3/S23) a un vehículo evasor de obstáculos."""

    def __init__(self, seed=12345):
        self.seed = int(seed)
        self.rng = np.random.default_rng(self.seed)

        # Parámetros explorables en Fase 0
        self.seed_frac = 0.30       # Fracción inicial de celdas activas en la grilla
        self.field_type = 'mixto'   # 'mixto', 'todas', 'cruz', 'diag', 'cuad', 'punto'
        self.obj_sep = 85           # Separación entre obstáculos
        self.obs_size = 1           # Escala de tamaño de los obstáculos (1..5)
        self.car_speed = 14.0       # Velocidad base del vehículo
        self.sense_r = 2            # Radio de dilatación para detección de obstáculos
        self.sens_gain = 1.5        # Ganancia de los sensores de proximidad
        self.max_stim_prob = 0.45   # Límite de probabilidad por paso (evita saturación instantánea)
        self.wiring = 'ipsi'        # 'ipsi' (evita obstáculos) o 'contra' (embiste obstáculos)
        self.sens_feedback = True   # Activar/desactivar inyección sensorial en la grilla

        # Estado de la simulación
        self.step = 0
        self.crash_obj = 0
        self.crash_border = 0
        self.dist_traveled = 0.0
        self.crashes_consec = 0
        self.trail = []
        self.flash = 0
        self.flash_color = '#ffffff'
        self.last_dist = [float(MAXR)] * NRAY
        self.last_u = 0.0
        self.last_w = 0.0
        self.last_f1 = 0.0
        self.last_f2 = 0.0
        self.last_ext_stim = np.zeros(M, dtype=np.uint8)

        # Historial corto de tasas de actividad
        self.rate_global_hist = np.zeros(HIST_LEN, dtype=np.float32)
        self.rate_der_hist = np.zeros(HIST_LEN, dtype=np.float32)
        self.rate_izq_hist = np.zeros(HIST_LEN, dtype=np.float32)

        # Arena 2D
        self.obstacle = np.zeros((PLANE, PLANE), dtype=np.uint8)
        self.obs_x = np.zeros(0, dtype=np.int32)
        self.obs_y = np.zeros(0, dtype=np.int32)
        self._obs_dirty = True
        self._dilated = None
        self._ds = np.arange(RAYSTEP, MAXR + 1, RAYSTEP, dtype=np.float64)

        self._setup_zones()
        self.reset()

    # -----------------------------------------------------------------
    # A. ARQUITECTURA DE ZONAS SENSORIALES Y MOTORAS EN LA GRILLA 40x40
    # -----------------------------------------------------------------
    def _setup_zones(self):
        self.sensor_ray = np.full(M, -1, dtype=np.int8)
        self.mask_izq = np.zeros(M, dtype=bool)
        self.mask_der = np.zeros(M, dtype=bool)

        for i in range(M):
            px, py = float(PX[i]), float(PY[i])
            for (cx, cy, ray, a2, b2) in SENSOR_ELLIPSES:
                if ((px - cx) ** 2 / a2 + (py - cy) ** 2 / b2) <= 1.0:
                    self.sensor_ray[i] = ray
            if 0.5 <= px <= 14.5 and 15.5 <= py <= 29.5:
                self.mask_izq[i] = True
            if 15.5 <= px <= 29.5 and 0.5 <= py <= 14.5:
                self.mask_der[i] = True

        self.n_izq = int(self.mask_izq.sum())
        self.n_der = int(self.mask_der.sum())

    # -----------------------------------------------------------------
    # B. ENTORNO 2D (ARENA CUADRADA 1000x1000 Y OBSTÁCULOS)
    # -----------------------------------------------------------------
    def _paint_rect(self, x0, y0, w, h, obs_type):
        x1 = max(0, _round(x0))
        y1 = max(0, _round(y0))
        x2 = min(PLANE, _round(x0 + w))
        y2 = min(PLANE, _round(y0 + h))
        if x1 < x2 and y1 < y2:
            self.obstacle[y1:y2, x1:x2] = obs_type

    def _place_figure(self, kind, cx, cy):
        s = max(1, int(self.obs_size))
        if kind == 'diag':
            for i in range(12):
                self._paint_rect(cx + i * s, cy + i * s, s, s, 2)
        elif kind == 'cuad':
            self._paint_rect(cx, cy, 4 * s, s, 4)
            self._paint_rect(cx, cy + 3 * s, 4 * s, s, 4)
            self._paint_rect(cx, cy, s, 4 * s, 4)
            self._paint_rect(cx + 3 * s, cy, s, 4 * s, 4)
        elif kind == 'cruz':
            self._paint_rect(cx + 3 * s, cy, s, 7 * s, 1)
            self._paint_rect(cx, cy + 3 * s, 7 * s, s, 1)
        else:
            p = 2 * s - 1
            self._paint_rect(cx, cy, p, p, 3)

    def build_field(self):
        self.obstacle.fill(0)

        presets = {
            'mixto': ['cruz', 'diag', 'punto'],
            'todas': ['cruz', 'diag', 'cuad', 'punto'],
        }
        kinds = presets.get(self.field_type, [self.field_type])

        k = 0
        cy = 60
        while cy < PLANE - 30:
            cx = 60
            while cx < PLANE - 30:
                self._place_figure(kinds[k % len(kinds)], cx, cy)
                k += 1
                cx += self.obj_sep
            cy += self.obj_sep

        # Dejar despejado el centro para el punto de partida del vehículo
        c = PLANE // 2
        r_clear = CAR_R + 25
        self.obstacle[c - r_clear:c + r_clear, c - r_clear:c + r_clear] = 0

        ys, xs = np.nonzero(self.obstacle)
        self.obs_x = xs.astype(np.int32)
        self.obs_y = ys.astype(np.int32)

        self._obs_dirty = True
        self._rebuild_dilated()

    def _rebuild_dilated(self):
        occ = self.obstacle != 0
        r = int(self.sense_r)
        if r <= 0:
            self._dilated = occ
            return
        dil = np.zeros_like(occ)
        for b in range(-r, r + 1):
            ys = slice(max(0, -b), PLANE - max(0, b))
            yd = slice(max(0, b), PLANE - max(0, -b))
            for a in range(-r, r + 1):
                xs = slice(max(0, -a), PLANE - max(0, a))
                xd = slice(max(0, a), PLANE - max(0, -a))
                dil[yd, xd] |= occ[ys, xs]
        self._dilated = dil

    # -----------------------------------------------------------------
    # C. CICLO SENSORIOMOTOR: SENSADO -> CONWAY (B3/S23) -> MOTORES
    # -----------------------------------------------------------------
    def ray_dist(self, ox, oy, ang):
        x = ox + math.cos(ang) * self._ds
        y = oy + math.sin(ang) * self._ds
        oob = (x < 0) | (y < 0) | (x >= PLANE) | (y >= PLANE)
        xi = np.clip(np.floor(x + 0.5).astype(np.int64), 0, PLANE - 1)
        yi = np.clip(np.floor(y + 0.5).astype(np.int64), 0, PLANE - 1)
        stop = oob | (self._dilated[yi, xi] & ~oob)
        k = int(np.argmax(stop))
        return float(self._ds[k]) if stop[k] else float(MAXR)

    def encode_sensors(self):
        """Convierte las 7 distancias de rayos en activaciones sobre las elipses sensoriales."""
        ext_stim = np.zeros(M, dtype=np.uint8)
        s_vals = np.zeros(NRAY, dtype=np.float32)

        for a in range(NRAY):
            d = self.ray_dist(self.car_x, self.car_y, self.car_dir + SENSOR_ANGLES[a])
            self.last_dist[a] = d
            prox = max(0.0, (1.0 - d / MAXR) * self.sens_gain)
            s_vals[a] = min(self.max_stim_prob, prox)

        if not self.sens_feedback:
            return ext_stim

        in_ellipse = self.sensor_ray >= 0
        probs = np.where(in_ellipse, s_vals[np.maximum(0, self.sensor_ray)], 0.0)
        rnd = self.rng.random(M, dtype=np.float32)
        ext_stim[in_ellipse & (rnd < probs)] = 1
        return ext_stim

    @staticmethod
    def _count_neighbors_moore(G):
        """Conteo vectorizado en NumPy de los 8 vecinos de Moore (bordes fijos en 0)."""
        P = np.zeros((N + 2, N + 2), dtype=np.uint8)
        P[1:-1, 1:-1] = G
        return (
            P[:-2, :-2] + P[:-2, 1:-1] + P[:-2, 2:] +
            P[1:-1, :-2]               + P[1:-1, 2:] +
            P[2:, :-2]  + P[2:, 1:-1]  + P[2:, 2:]
        )

    def step_conway(self, ext_stim):
        """Regla clásica determinista del Juego de la Vida de Conway (B3/S23)."""
        G = self.grid.reshape(N, N)
        ext_2d = (ext_stim != 0).reshape(N, N)

        vecinos = self._count_neighbors_moore(G)
        nace = (G == 0) & (vecinos == 3)
        sobrevive = (G == 1) & ((vecinos == 2) | (vecinos == 3))

        nxt = nace | sobrevive | ext_2d
        self.grid = nxt.astype(np.uint8).ravel()

    def decode_motors(self):
        """Lee la fracción de celdas activas en los parches motores derecho (f1) e izquierdo (f2)."""
        act = self.grid != 0
        f1 = int(np.count_nonzero(act & self.mask_der)) / self.n_der
        f2 = int(np.count_nonzero(act & self.mask_izq)) / self.n_izq

        w_max, w_min, f_max = 5.0, 1.0, 0.8
        s1 = (f1 * (w_max - w_min) / f_max + w_min) if f1 < f_max else w_max
        s2 = (f2 * (w_max - w_min) / f_max + w_min) if f2 < f_max else w_max

        self.last_u = (s1 + s2) / 5.0
        self.last_w = (s1 - s2) / 5.0 if self.wiring == 'ipsi' else (s2 - s1) / 5.0
        self.last_f1 = f1
        self.last_f2 = f2

    def _hits_obstacle(self, x, y):
        if x < CAR_R or y < CAR_R or x >= PLANE - CAR_R or y >= PLANE - CAR_R:
            return 2  # Choque con borde de la arena
        for a in range(6):
            ang = a * math.pi / 3.0
            xi = _round(x + math.cos(ang) * CAR_R)
            yi = _round(y + math.sin(ang) * CAR_R)
            if 0 <= xi < PLANE and 0 <= yi < PLANE and self.obstacle[yi, xi] != 0:
                return 1
        xi, yi = _round(x), _round(y)
        return 1 if (0 <= xi < PLANE and 0 <= yi < PLANE and self.obstacle[yi, xi] != 0) else 0

    def reset_car(self):
        self.car_x = PLANE * 0.5
        self.car_y = PLANE * 0.5
        self.car_dir = float(self.rng.random() * 2.0 * math.pi)
        self.crashes_consec = 0
        self.trail = []

    def move_car(self):
        dt = 0.2
        self.car_dir = math.fmod(self.car_dir - 5.0 * self.last_w * dt, 2.0 * math.pi)
        adv = self.last_u * dt * self.car_speed
        nx = self.car_x + math.cos(self.car_dir) * adv
        ny = self.car_y + math.sin(self.car_dir) * adv

        hit = self._hits_obstacle(nx, ny)
        if hit:
            if hit == 2:
                self.crash_border += 1
            else:
                self.crash_obj += 1
            self.flash = 6
            self.flash_color = '#f85149' if hit == 2 else '#ffd33d'
            self.crashes_consec += 1
            self.car_dir = math.fmod(self.car_dir + math.pi / 2.0 + (float(self.rng.random()) - 0.5), 2.0 * math.pi)
            if self.crashes_consec >= CRASH_RESET:
                self.reset_car()
        else:
            self.car_x, self.car_y = nx, ny
            self.crashes_consec = max(0, self.crashes_consec - 1)
            self.dist_traveled += adv
            self.trail.append((self.car_x, self.car_y))
            if len(self.trail) > 220:
                self.trail.pop(0)

    def _update_history(self):
        self.rate_global_hist[:-1] = self.rate_global_hist[1:]
        self.rate_der_hist[:-1] = self.rate_der_hist[1:]
        self.rate_izq_hist[:-1] = self.rate_izq_hist[1:]

        self.rate_global_hist[-1] = float(np.count_nonzero(self.grid)) / float(M)
        self.rate_der_hist[-1] = float(self.last_f1)
        self.rate_izq_hist[-1] = float(self.last_f2)

    def advance(self):
        """Avanza exactamente un paso del bucle sensoriomotor completo."""
        ext_stim = self.encode_sensors()
        self.last_ext_stim = ext_stim
        self.step_conway(ext_stim)
        self.decode_motors()
        self.move_car()
        self._update_history()
        self.step += 1

    def reset(self):
        self.rng = np.random.default_rng(self.seed)
        self.build_field()

        # Inicializar grilla aleatoria con densidad seed_frac
        self.grid = (self.rng.random(M) < self.seed_frac).astype(np.uint8)
        self.last_ext_stim = np.zeros(M, dtype=np.uint8)

        self.reset_car()
        self.last_dist = [
            self.ray_dist(self.car_x, self.car_y, self.car_dir + ang)
            for ang in SENSOR_ANGLES
        ]
        self.step = 0
        self.crash_obj = 0
        self.crash_border = 0
        self.dist_traveled = 0.0
        self.flash = 0
        self.rate_global_hist.fill(0.0)
        self.rate_der_hist.fill(0.0)
        self.rate_izq_hist.fill(0.0)
        self.decode_motors()

    def hud_text(self):
        act = int(np.count_nonzero(self.grid))
        dstr = ' '.join(f'{d:3.0f}' for d in self.last_dist)
        cableado = 'ipsilateral (evita)' if self.wiring == 'ipsi' else 'contralateral (embiste)'
        return (
            f"Paso {self.step:5d} | Regla: Conway Clásico (B3/S23) | Arena: cuadrada {PLANE}×{PLANE}\n"
            f"Choques: obstáculos={self.crash_obj:4d} | bordes={self.crash_border:4d} | distancia={self.dist_traveled:7.0f}\n"
            f"Motores: f1(der)={self.last_f1:.2f} | f2(izq)={self.last_f2:.2f} -> vel={self.last_u:.2f}, giro={self.last_w:+.2f} [{cableado}]\n"
            f"Sensores [0 +30 +45 +90 -30 -45 -90] = {dstr} | Celdas vivas={act:4d}/{M} ({100.0 * act / M:4.1f}%)"
        )


# =====================================================================
# 3. INTERFAZ GRÁFICA LOCAL (TKINTER) Y EJECUCIÓN POR CONSOLA
# =====================================================================
BG =     '#0d1117'
PANEL =  '#161b22'
LINE =   '#30363d'
TXT =    '#e6edf3'
MUTED =  '#8b949e'
ACCENT = '#58a6ff'
ALIVE =  '#39d353'
STIM =   '#ffa657'

AW = 420
BW = 400
TW = 330
AS = AW / PLANE
CS = BW // N


def _rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


OBS_COLORS = {
    1: _rgb('#f0f6fc'),
    2: _rgb('#ffa657'),
    3: _rgb('#f778ba'),
    4: _rgb('#56d4dd'),
}


class Fase0App:
    def __init__(self, root, sim):
        import tkinter as tk
        from tkinter import ttk
        self.tk = tk
        self.ttk = ttk
        self.root = root
        self.sim = sim

        self.running = False
        self.fps = 20
        self.show_rays = True
        self.ff_thread = None
        self.ff_total = 0
        self.ff_left = 0
        self.ff_lock = threading.Lock()

        root.title('Bootcamp IA Bioinspirada - Fase 0: Conway Clásico (B3/S23) + Vehículo 2D')
        root.configure(bg=BG)

        style = ttk.Style()
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('.', background=PANEL, foreground=TXT, fieldbackground='#21262d')
        style.configure(
            'TCombobox',
            fieldbackground='#21262d',
            background='#30363d',
            foreground=TXT,
            arrowcolor=TXT,
        )
        style.map(
            'TCombobox',
            fieldbackground=[('readonly', '#21262d')],
            selectbackground=[('readonly', '#21262d')],
            selectforeground=[('readonly', TXT)],
            foreground=[('readonly', TXT)],
        )

        outer = tk.Frame(root, bg=BG)
        outer.pack(fill='both', expand=True, padx=10, pady=8)

        tk.Label(
            outer, bg=BG, fg=TXT, font=('Helvetica', 13, 'bold'), anchor='w',
            text='Fase 0 - Línea base: Juego de la Vida de Conway (B3/S23) + Vehículo de Braitenberg'
        ).pack(fill='x', pady=(0, 4))

        top = tk.Frame(outer, bg=BG)
        top.pack(fill='x')

        # Panel 1: Arena 2D
        pa = tk.Frame(top, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        pa.pack(side='left', padx=(0, 8), anchor='n')
        tk.Label(pa, text='1. ARENA CUADRADA (1000×1000)', bg=PANEL, fg=MUTED,
                 font=('Helvetica', 9, 'bold')).pack(anchor='w', padx=8, pady=(6, 2))
        self.cv_arena = tk.Canvas(pa, width=AW, height=AW, bg='#05080c', highlightthickness=0)
        self.cv_arena.pack(padx=8, pady=(0, 8))

        # Panel 2: Grilla Conway 40x40
        pb = tk.Frame(top, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        pb.pack(side='left', padx=(0, 8), anchor='n')
        tk.Label(pb, text='2. GRILLA DE CONWAY 40×40 (B3/S23)', bg=PANEL, fg=MUTED,
                 font=('Helvetica', 9, 'bold')).pack(anchor='w', padx=8, pady=(6, 2))
        self.cv_brain = tk.Canvas(pb, width=BW, height=BW, bg='#05080c', highlightthickness=0)
        self.cv_brain.pack(padx=8, pady=(0, 8))

        # Panel 3: Telemetría y Leyenda
        pt = tk.Frame(top, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        pt.pack(side='left', anchor='n')
        tk.Label(pt, text='3. ACTIVIDAD EN EL TIEMPO', bg=PANEL, fg=MUTED,
                 font=('Helvetica', 9, 'bold')).pack(anchor='w', padx=8, pady=(6, 2))
        self.cv_rate = tk.Canvas(pt, width=TW, height=230, bg='#05080c', highlightthickness=0)
        self.cv_rate.pack(padx=8, pady=(2, 8))

        legend = (
            "Guía visual de la grilla:\n"
            "- Verde brillante: celda viva (1)\n"
            "- Naranja: estímulo sensorial inyectado\n"
            "- Fondo azul: elipses de entrada sensorial\n"
            "- Cuadrante sup. der.: zona motora Der (f1)\n"
            "- Cuadrante inf. izq.: zona motora Izq (f2)\n\n"
            "Experimentos sugeridos (Fase 0):\n"
            "1. Alterna Cableado (evita vs. embiste)\n"
            "2. Cambia Densidad inicial y observa si\n"
            "   Conway se extingue o se estanca\n"
            "3. Apaga Input Sensorial para comparar"
        )
        tk.Label(pt, text=legend, bg=PANEL, fg=MUTED, font=('Helvetica', 8),
                 justify='left', anchor='w').pack(fill='x', padx=10, pady=(0, 8))

        # HUD inferior
        info_frame = tk.Frame(outer, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        info_frame.pack(fill='x', pady=(8, 0))
        self.hud = tk.Label(info_frame, bg=PANEL, fg=TXT, font=('Courier', 9),
                            justify='left', anchor='w', text='')
        self.hud.pack(side='left', padx=8, pady=5)

        self._build_controls(outer)

        self.img_arena = None
        self.img_brain = None
        self.item_arena = self.cv_arena.create_image(0, 0, anchor='nw')
        self.item_brain = self.cv_brain.create_image(0, 0, anchor='nw')
        self._arena_bg_ready = False
        self._build_brain_static()

        self.draw()
        self.update_hud()
        self.root.after(50, self._tick)

    def _row(self, parent):
        f = self.tk.Frame(parent, bg=PANEL)
        f.pack(fill='x', pady=3)
        return f

    def _btn(self, parent, text, cmd, primary=False):
        b = self.tk.Button(
            parent, text=text, command=cmd,
            bg=ACCENT if primary else '#21262d',
            fg='#0d1117' if primary else TXT,
            activebackground=ACCENT if primary else '#30363d',
            relief='flat',
            font=('Helvetica', 9, 'bold' if primary else 'normal'),
            padx=9, pady=3, highlightthickness=0
        )
        b.pack(side='left', padx=3)
        return b

    def _toggle(self, parent, label, getter, setter):
        b = self.tk.Button(parent, relief='flat', font=('Helvetica', 9), padx=9, pady=3, highlightthickness=0)

        def paint():
            on = getter()
            b.config(text=f'{label}: {"ON" if on else "OFF"}',
                     bg=ALIVE if on else '#21262d',
                     fg='#0d1117' if on else TXT)

        def click():
            setter(not getter())
            paint()

        b.config(command=click)
        paint()
        b.pack(side='left', padx=4)
        return b

    def _slider(self, parent, label, lo, hi, res, val, cb, width=95, fmt=None):
        box = self.tk.Frame(parent, bg=PANEL)
        box.pack(side='left', padx=6)
        self.tk.Label(box, text=label, bg=PANEL, fg=MUTED, font=('Helvetica', 9)).pack(side='left')
        var = self.tk.DoubleVar(value=val)
        fmt_fn = fmt or (lambda v: str(int(v)) if float(v) == int(v) else f'{v:.2f}')
        vl = self.tk.Label(box, text=fmt_fn(val), bg=PANEL, fg=TXT, font=('Courier', 9), width=5, anchor='w')

        def on_change(_v):
            v = var.get()
            vl.config(text=fmt_fn(v))
            cb(v)

        s = self.tk.Scale(
            box, from_=lo, to=hi, resolution=res, orient='horizontal', variable=var,
            command=on_change, showvalue=0, length=width,
            bg='#30363d', fg=TXT, troughcolor='#0d1117',
            highlightthickness=0, sliderrelief='raised', bd=1,
            activebackground=ACCENT
        )
        s.pack(side='left', padx=(4, 0))
        vl.pack(side='left', padx=(4, 0))
        return var

    def _combo(self, parent, label, options, value, cb, width=20):
        box = self.tk.Frame(parent, bg=PANEL)
        box.pack(side='left', padx=6)
        self.tk.Label(box, text=label, bg=PANEL, fg=MUTED, font=('Helvetica', 9)).pack(side='left')
        labels = [l for _, l in options]
        keys = [k for k, _ in options]
        var = self.tk.StringVar(value=dict(options)[value])
        c = self.ttk.Combobox(box, values=labels, textvariable=var, state='readonly', width=width)
        c.pack(side='left', padx=4)
        c.bind('<<ComboboxSelected>>', lambda _e: cb(keys[labels.index(var.get())]))
        return var

    def _build_controls(self, parent):
        s = self.sim
        panel = self.tk.Frame(parent, bg=PANEL, highlightbackground=LINE, highlightthickness=1)
        panel.pack(fill='x', pady=(6, 0), ipadx=4, ipady=4)

        r1 = self._row(panel)
        self.play_btn = self._btn(r1, '> Iniciar', self.toggle_run, primary=True)
        self._btn(r1, 'Paso', lambda: (not self.running) and (s.advance(), self.draw(), self.update_hud()))
        self._btn(r1, 'Reiniciar', self.do_reset)
        self._btn(r1, '>> +1.000 pasos', lambda: self.fast_forward(1000))
        self.ff_status = self.tk.Label(r1, text='paso 0', bg=PANEL, fg=MUTED, font=('Helvetica', 9))
        self.ff_status.pack(side='left', padx=8)

        self._combo(
            r1, 'Cableado',
            [('ipsi', 'Ipsilateral (evita)'), ('contra', 'Contralateral (embiste)')],
            s.wiring, lambda k: setattr(s, 'wiring', k), width=21
        )
        self._combo(
            r1, 'Obstáculos',
            [('mixto', 'Mixto'), ('todas', 'Todos'), ('cruz', 'Cruces'),
             ('diag', 'Diagonales'), ('cuad', 'Cuadrados'), ('punto', 'Puntos')],
            s.field_type, self._set_field, width=12
        )
        self._slider(r1, 'Tam. Obst.', 1, 5, 1, s.obs_size,
                     self._set_obs_size, width=75, fmt=lambda v: f'{int(v)}x')

        r2 = self._row(panel)
        self._toggle(r2, 'Input Sensorial', lambda: s.sens_feedback, lambda v: setattr(s, 'sens_feedback', v))
        self._toggle(r2, 'Rayos', lambda: self.show_rays, self._set_show_rays)        
        self._slider(r2, 'Densidad inicial', 5, 80, 5, int(s.seed_frac * 100),
                     self._set_seed_frac, fmt=lambda v: f'{int(v)}%')
        self._slider(r2, 'Ganancia Sens.', 0.25, 3.0, 0.25, s.sens_gain,
                     lambda v: setattr(s, 'sens_gain', float(v)))
        self._slider(r2, 'Vel. Carro', 4, 30, 1, s.car_speed,
                     lambda v: setattr(s, 'car_speed', float(v)))
        self._slider(r2, 'FPS', 1, 60, 1, self.fps,
                     lambda v: setattr(self, 'fps', max(1, int(v))))

    def _busy(self):
        return self.ff_thread is not None and self.ff_thread.is_alive()

    def stop_run(self):
        self.running = False
        self.play_btn.config(text='> Iniciar')

    def toggle_run(self):
        if self._busy():
            return
        self.running = not self.running
        self.play_btn.config(text='|| Pausar' if self.running else '> Iniciar')

    def do_reset(self):
        if self._busy():
            return
        self.stop_run()
        self.sim.reset()
        self.ff_status.config(text='paso 0')
        self.draw()
        self.update_hud()

    def _set_field(self, field):
        self.sim.field_type = field
        self.do_reset()

    def _set_seed_frac(self, val):
        new_frac = float(val) / 100.0
        if abs(new_frac - self.sim.seed_frac) < 1e-9:
            return
        self.sim.seed_frac = new_frac
        self.do_reset()

    def _set_obs_size(self, val):
        new_size = int(val)
        if new_size == self.sim.obs_size:
            return
        self.sim.obs_size = new_size
        self.do_reset()

    def _set_show_rays(self, val):
        self.show_rays = val
        if not self._busy():
            self.draw()

    def fast_forward(self, n):
        if self._busy():
            return
        self.stop_run()
        self.ff_total = n
        self.ff_left = n
        self.ff_status.config(text='avanzando... 0%')

        def work():
            left = n
            while left > 0:
                chunk = min(200, left)
                for _ in range(chunk):
                    self.sim.advance()
                left -= chunk
                with self.ff_lock:
                    self.ff_left = left

        self.ff_thread = threading.Thread(target=work, daemon=True)
        self.ff_thread.start()
        self.root.after(100, self._poll_ff)

    def _poll_ff(self):
        with self.ff_lock:
            left = self.ff_left
        if self._busy():
            pct = int(round((self.ff_total - left) / self.ff_total * 100))
            self.ff_status.config(text=f'avanzando... {pct}%')
            self.root.after(100, self._poll_ff)
        else:
            self.ff_status.config(text=f'paso {self.sim.step}')
            self.draw()
            self.update_hud()

    def _tick(self):
        if self.running and not self._busy():
            self.sim.advance()
            self.draw()
            self.update_hud()
        self.root.after(max(1, int(1000 / self.fps)), self._tick)

    def _photo(self, arr):
        h, w = arr.shape[:2]
        data = f'P6 {w} {h} 255 '.encode() + np.ascontiguousarray(arr, np.uint8).tobytes()
        return self.tk.PhotoImage(data=data, format='PPM')

    def _arena_image(self):
        s = self.sim
        img = np.full((AW, AW, 3), (5, 8, 12), dtype=np.uint8)
        if s.obs_x.size:
            types = s.obstacle[s.obs_y, s.obs_x]
            cols = np.zeros((s.obs_x.size, 3), dtype=np.uint8)
            for t, c in OBS_COLORS.items():
                cols[types == t] = c
            px = np.clip((s.obs_x * AS).astype(np.int32), 0, AW - 1)
            py = np.clip((s.obs_y * AS).astype(np.int32), 0, AW - 1)
            img[py, px] = cols
        return img

    def _build_brain_static(self):
        s = self.sim
        base = np.full((M, 3), (12, 16, 22), dtype=np.float64)
        base[s.mask_izq] = np.array((57, 211, 83)) * 0.16
        base[s.mask_der] = np.array((255, 166, 87)) * 0.16
        ell = s.sensor_ray >= 0
        base[ell] = base[ell] * 0.45 + np.array((31, 111, 235)) * 0.55
        self._bstatic = base.reshape(N, N, 3)

    def _brain_image(self):
        s = self.sim
        img = np.repeat(np.repeat(self._bstatic.astype(np.uint8), CS, 0), CS, 1)
        view = img.reshape(N, CS, N, CS, 3).transpose(0, 2, 1, 3, 4)

        act = (s.grid != 0).reshape(N, N)
        stim = (s.last_ext_stim != 0).reshape(N, N)

        comp = np.where(act[:, :, None], np.array(_rgb(ALIVE), dtype=np.uint8), self._bstatic.astype(np.uint8))
        comp = np.where(stim[:, :, None], np.array(_rgb(STIM), dtype=np.uint8), comp)

        paint = act | stim
        inner = view[:, :, 1:, 1:, :]
        view[:, :, 1:, 1:, :] = np.where(paint[:, :, None, None, None], comp[:, :, None, None, :], inner)
        return img

    def _draw_rates(self):
        cv = self.cv_rate
        cv.delete('all')
        W, H = TW, 230

        for frac in (0.25, 0.50, 0.75):
            y = H - int(frac * (H - 28)) - 12
            cv.create_line(0, y, W, y, fill='#1b222c', width=1)
            cv.create_text(4, y - 6, text=f'{frac:.2f}', fill=MUTED, anchor='w', font=('Courier', 8))

        xs = np.linspace(0, W - 1, HIST_LEN)

        def plot_curve(arr, color, width=1.5):
            ys = H - 12 - np.clip(arr, 0.0, 1.0) * (H - 28)
            pts = []
            for x, y in zip(xs, ys):
                pts.extend((float(x), float(y)))
            cv.create_line(*pts, fill=color, width=width)

        plot_curve(self.sim.rate_global_hist, '#8b949e', width=1.2)
        plot_curve(self.sim.rate_der_hist, '#ffa657', width=2.0)
        plot_curve(self.sim.rate_izq_hist, '#39d353', width=2.0)

        # Leyenda con color correspondiente a cada curva
        cv.create_text(W - 155, 12, text='Der (f1)', fill='#ffa657', anchor='e', font=('Helvetica', 8, 'bold'))
        cv.create_text(W - 78, 12, text='Izq (f2)', fill='#39d353', anchor='e', font=('Helvetica', 8, 'bold'))
        cv.create_text(W - 8, 12, text='Global', fill='#8b949e', anchor='e', font=('Helvetica', 8, 'bold'))

    def draw(self):
        s = self.sim
        cv = self.cv_arena
        if not self._arena_bg_ready or s._obs_dirty:
            self.img_arena = self._photo(self._arena_image())
            cv.itemconfig(self.item_arena, image=self.img_arena)
            self._arena_bg_ready = True
            s._obs_dirty = False
        cv.delete('ov')

        if len(s.trail) > 1:
            pts = []
            for (x, y) in s.trail:
                pts.extend((x * AS, y * AS))
            cv.create_line(*pts, fill='#2f6fa8', width=1.2, tags='ov')

        if self.show_rays:
            for a in range(NRAY):
                ang = s.car_dir + SENSOR_ANGLES[a]
                d = s.last_dist[a]
                ex = s.car_x + math.cos(ang) * d
                ey = s.car_y + math.sin(ang) * d
                inten = max(0.0, 1.0 - d / MAXR)
                g = int(60 + 150 * inten)
                cv.create_line(s.car_x * AS, s.car_y * AS, ex * AS, ey * AS,
                               fill=f'#{g // 3:02x}{g:02x}ff', width=1, tags='ov')

        cd, sd = math.cos(s.car_dir), math.sin(s.car_dir)
        pts = []
        for (lx, ly) in ((CAR_R * 1.4, 0), (-CAR_R, CAR_R * 0.85), (-CAR_R, -CAR_R * 0.85)):
            pts.extend(((s.car_x + lx * cd - ly * sd) * AS, (s.car_y + lx * sd + ly * cd) * AS))
        cv.create_polygon(*pts, fill=ACCENT, outline='', tags='ov')

        if s.flash > 0:
            rr = CAR_R * AS * (2.0 + 2.0 * (1.0 - s.flash / 6.0))
            cv.create_oval(s.car_x * AS - rr, s.car_y * AS - rr,
                           s.car_x * AS + rr, s.car_y * AS + rr,
                           outline=s.flash_color, width=2, tags='ov')
            s.flash -= 1

        self.img_brain = self._photo(self._brain_image())
        self.cv_brain.itemconfig(self.item_brain, image=self.img_brain)
        self._draw_rates()

    def update_hud(self):
        self.hud.config(text=self.sim.hud_text())
        if not self._busy():
            self.ff_status.config(text=f'paso {self.sim.step}')


def run_headless(sim, steps, report_every=1000):
    print(f"Semilla={sim.seed} | Regla=Conway B3/S23 | Cableado={sim.wiring} | Feedback={'ON' if sim.sens_feedback else 'OFF'}")
    for _ in range(steps):
        sim.advance()
        if report_every and sim.step % report_every == 0:
            act_pct = 100.0 * float(np.count_nonzero(sim.grid)) / float(M)
            print(
                f"  paso {sim.step:5d} | choques obj={sim.crash_obj:4d} borde={sim.crash_border:4d} | "
                f"dist={sim.dist_traveled:8.0f} | vivas={act_pct:5.1f}%"
            )
    print("\n" + sim.hud_text())


def main():
    ap = argparse.ArgumentParser(description='Fase 0 - Conway Clásico (B3/S23) + Vehículo 2D')
    ap.add_argument('--headless', type=int, metavar='PASOS', help='Ejecuta N pasos por consola sin GUI')
    ap.add_argument('--seed', type=int, default=12345)
    ap.add_argument('--seed-frac', type=float, default=0.30, help='Densidad inicial de celdas vivas (0.05..0.90)')
    ap.add_argument('--wiring', default='ipsi', choices=['ipsi', 'contra'])
    ap.add_argument('--field', default='mixto', choices=['mixto', 'todas', 'cruz', 'diag', 'cuad', 'punto'])
    ap.add_argument('--no-feedback', action='store_true', help='Desactiva la entrada sensorial')
    ap.add_argument('--obs-size', type=int, default=1, help='Escala de tamaño de obstáculos (1..5)')
    args = ap.parse_args()

    sim = ConwayBaseSim(seed=args.seed)
    sim.seed_frac = args.seed_frac
    sim.wiring = args.wiring
    sim.field_type = args.field
    sim.obs_size = max(1, min(5, args.obs_size))
    if args.no_feedback:
        sim.sens_feedback = False
    sim.reset()

    if args.headless:
        run_headless(sim, args.headless)
        return

    try:
        import tkinter as tk
    except ImportError:
        print('tkinter no está disponible en este entorno. Ejecuta con: python conway_base.py --headless 2000', file=sys.stderr)
        sys.exit(1)

    root = tk.Tk()
    Fase0App(root, sim)
    root.mainloop()


if __name__ == '__main__':
    main()