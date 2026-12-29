from matplotlib import pyplot as plt
import numpy as np
import scienceplots
dane_czas = []
dane_h = []
dane_V = []
def fun(x):
    G = 9.81
    val = (2*G*x)
    return val

def main() -> None:
    plt.style.use(['science', 'grid', 'no-latex'])
    x = np.linspace(0, 100, 1)
    y = fun(x)
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    axis = ax[0, 0]
    axis.plot(x, y, '-', color='black')
    axis.legend(loc='lower left', fontsize=10)
    axis.set_xlabel('', fontsize='10')
    axis.set_ylabel('', fontsize='10')
