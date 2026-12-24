# -*- coding: utf-8 -*-
# ЛР2. Приём и фильтрация сигнала виртуального датчика температуры
# Источник данных - математическая модель (гармоники + шум), лекции 2-3.
import numpy as np
import matplotlib.pyplot as plt

# --- параметры ---
A = [1.0, 0.5, 0.25]     # амплитуды гармоник
F = [0.05, 0.1, 0.4]     # частоты гармоник
NOISE = 0.3              # шум датчика
FS = 1.0                 # частота дискретизации, Гц
T = 120                  # длительность наблюдения, с
N = 12                   # период сглаживания EMA
ALPHA = 2.0 / (1 + N)    # сглаживающий фактор

# --- приём данных от источника ---
n = np.arange(0, T, 1 / FS)
signal = np.zeros_like(n)
for a, f in zip(A, F):
    signal = signal + a * np.sin(2 * np.pi * f * n)
signal = signal + NOISE * np.random.randn(len(n))  # шум

# --- буфер принятых данных ---
buffer = signal.copy()
print('принято отсчётов:', len(buffer))

# --- дискретизация уже выполнена на шаге генерации (шаг 1/FS) ---

# --- фильтр EMA ---
filtered = np.zeros_like(buffer)
ema = buffer[0]
for i in range(len(buffer)):
    ema = buffer[i] * ALPHA + ema * (1 - ALPHA)
    filtered[i] = ema

# --- график ---
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(n, buffer, color='0.7', lw=0.8, label='сырой сигнал с шумом')
ax.plot(n, filtered, color='C0', lw=1.8, label='после фильтра EMA (N=%d)' % N)
ax.set_title('Сигнал датчика температуры до и после фильтрации')
ax.set_xlabel('t, с')
ax.set_ylabel('T, °C')
ax.legend()
ax.grid(True)
fig.tight_layout()
fig.savefig('pr2_result.png', dpi=150)
print('график сохранён в pr2_result.png')
