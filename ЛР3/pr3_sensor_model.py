# -*- coding: utf-8 -*-
# ЛР3. Модель аппаратной части: виртуальный датчик DS18B20,
# дискретизация и предварительная обработка (EMA и скользящее среднее).
import numpy as np
import matplotlib.pyplot as plt


class Sensor:
    """Виртуальная модель цифрового датчика температуры DS18B20."""

    def __init__(self, name='DS18B20 (virtual)', amplitudes=(1.0, 0.5, 0.25),
                 freqs=(0.05, 0.1, 0.4), noise=0.3, fs=1.0, t_total=120):
        self.name = name
        self.amplitudes = amplitudes
        self.freqs = freqs
        self.noise = noise
        self.fs = fs
        self.t_total = t_total

    def sample(self):
        """Отсчёты сигнала с дискретизацией по частоте fs."""
        n = np.arange(0, self.t_total, 1 / self.fs)
        s = np.zeros_like(n)
        for a, f in zip(self.amplitudes, self.freqs):
            s = s + a * np.sin(2 * np.pi * f * n)
        s = s + self.noise * np.random.randn(len(n))
        return n, s


def ema_filter(x, n_period=12):
    alpha = 2.0 / (1 + n_period)
    y = np.zeros_like(x)
    e = x[0]
    for i in range(len(x)):
        e = x[i] * alpha + e * (1 - alpha)
        y[i] = e
    return y


def moving_average(x, window=10):
    """Скользящее среднее: Yn = SUM(Xn-j * Bj), Bj = 1/window."""
    b = np.ones(window) / window
    return np.convolve(x, b, mode='same')


# --- модель датчика и приём данных ---
sensor = Sensor()
n, raw = sensor.sample()
print('датчик:', sensor.name)
print('отсчётов:', len(raw), '| fs =', sensor.fs, 'Гц')

# --- фильтрация ---
y_ema = ema_filter(raw, n_period=12)
y_ma = moving_average(raw, window=10)

# --- графики ---
fig, ax = plt.subplots(figsize=(10, 5.2))
ax.plot(n, raw, color='0.75', lw=0.8, label='сырой сигнал')
ax.plot(n, y_ema, color='C0', lw=1.7, label='EMA (N = 12)')
ax.plot(n, y_ma, color='C2', lw=1.7, label='скользящее среднее (окно 10)')
ax.set_title('Обработка сигнала виртуального датчика DS18B20')
ax.set_xlabel('t, с')
ax.set_ylabel('T, °C')
ax.legend()
ax.grid(True)
fig.tight_layout()
fig.savefig('pr3_result.png', dpi=150)

# разброс после фильтрации (шумоподобность)
print('СКО шума исходного сигнала: %.3f' % np.std(np.diff(raw)))
print('СКО EMA-фильтра:            %.3f' % np.std(np.diff(y_ema)))
print('СКО скользящего среднего:   %.3f' % np.std(np.diff(y_ma)))
print('график сохранён в pr3_result.png')
