import serial.tools.list_ports
from matplotlib import pyplot as plt
import numpy as np
from scipy.optimize import curve_fit
import csv
import time
import scienceplots
import os
import pandas as pd
from latex import *
import matplotlib as mpl
mpl.rcParams.update(mpl.rcParamsDefault)

time_axis = []
T_axis_test = [0.6, 3.3, 24.4, 70.3]
V1_axis = [0.79, 0.86, 1.533, 3.08]
V2_axis = [1.05, 1.12, 1.71, 3.10]

file_path = 'h=14mm_6W_v2.csv'

def function_for_fitting(x, a, b, c) -> float:
    value = x*x*a + x*b + c
    return value

def fit(x_data, y_data):
    p_optimal, p_covariance = curve_fit(f=function_for_fitting, xdata=x_data, ydata=y_data, p0=[0, 0, 0])
    return p_optimal

optimal_params1 = fit(V1_axis, T_axis_test)
optimal_params2 = fit(V2_axis, T_axis_test)
print(f'opt1: {optimal_params1}')
print(f'opt2: {optimal_params2}')

def voltage_to_temperature(V, params) -> float:
    value = function_for_fitting(V, *params)
    return value

def delta_temperature(V1, V2) -> float:
    temp_fix = 0
    T1 = function_for_fitting(V1, *optimal_params1)
    T2 = function_for_fitting(V2, *optimal_params2)
    dT = abs(T1-T2 + temp_fix)
    return dT

def save_to_csv(file_path, val_1, val_2, time_now) -> None:
    fix_for_temp = 0
    T1 = function_for_fitting(val_1, *optimal_params1)
    T2 = function_for_fitting(val_2, *optimal_params2)
    dT = abs(T1 - T2 + fix_for_temp)
    if os.path.exists(file_path):
        with open(file_path, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([time_now, T1, T2, dT])
            file.close()
    else:
        with open(file_path, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerows([['time', 'T1', 'T2', 'dT'], [time_now, T1, T2, dT]])
            print(f'file: {file_path} created successfully')
            file.close()

def read_csv(file_path, label) -> np.ndarray:
    d = pd.read_csv(file_path)
    x = d[label].to_numpy()
    return x

def plot_delta_temperature(x_data, *args):
    plt.style.use(['science', 'grid', 'no-latex'])
    plt.rc('font', family='Times new roman')
    fig, axis = plt.subplots(figsize=(12, 10))
    j=0
    for y_data in args:
        axis.plot(x_data, y_data[0], '-', label=y_data[1])
        j += 1

    # axis.plot(85, 18.46, 'o', ms=10, c='red', label='początek konwekcji')

    axis.legend(loc='upper left', fontsize=12)
    axis.set_xlabel(r'czas [s]', fontsize=18)
    axis.set_ylabel(r'temperatura [C]', fontsize=18)
    # axis.set_xlim(0, 600)
    plt.show()


def plot_sensor_test():
    v_model = np.linspace(0, 5, 100)
    t1_model = function_for_fitting(v_model, *optimal_params1)
    t2_model = function_for_fitting(v_model, *optimal_params2)

    plt.style.use(['science', 'grid', 'no-latex'])
    plt.rc('font', family='Times new roman')
    fig, axis = plt.subplots(figsize=(6, 5))

    axis.plot(V1_axis, T_axis_test, 'o', ms=10, c='red', label='V1')
    axis.plot(V2_axis, T_axis_test, 'o', ms=10, c='blue', label='V2')

    axis.plot(v_model, t1_model, '-', lw=1, c='pink', label='V1 teoria')
    axis.plot(v_model, t2_model, '-', lw=1, c='green', label='V2 teoria')

    axis.legend(loc='lower left', fontsize=10)
    axis.set_xlabel(r'napięcie (U) [V]', fontsize=18)
    axis.set_ylabel(r'temperatura (T) [C]', fontsize=18)

    plt.show()

def plot_answer() -> None:
    height = [8, 10, 14, 16]
    temp1 = [7.2, 4.6, 2.83, 0.98]
    temp_avg = []
    #for i in range(len(temp1)):
        #k = (temp1[i]+temp2[i])/2
        #temp_avg.append(k)

    fig, axis = plt.subplots(figsize=(6, 5))
    #axis.plot(height, temp2, 'o', c='black', ms=10, label='punkty początku konwekcji')
    axis.plot(height, temp1, 'o', c='black', ms=10, label='punkty początku konwekcji')

    #axis.fill_between(height, temp_avg, 15, label='obszar powstawania komórek')
    axis.legend(loc='upper right', fontsize=10)
    axis.set_xlabel(r'wysokość (H) [mm]', fontsize=18)
    axis.set_ylabel(r'różnica temperatur (T) [K]', fontsize=18)
    # plt.xlim([0, 0.021])
    # plt.ylim([0, 15])
    plt.show()

def port_listen(number=3) -> None:
    port_number = f'COM{number}'
    ports = serial.tools.list_ports.comports()
    serial_inst = serial.Serial()
    run = True
    i = 0
    v1=0
    port_list = []

    for onePort in ports:
        port_list.append(str(onePort))
        print(str(onePort))

    serial_inst.baudrate = 9600
    serial_inst.port = port_number
    serial_inst.open()

    while run:
        if serial_inst.in_waiting:
            packet = serial_inst.readline()
            data = packet.decode('utf')
            if data != '\n' and data != '':

                if i % 2 == 0:
                    v1 = float(data)
                    i += 1
                else:
                    save_to_csv(file_path, v1, float(data), (i-1)/2)
                    dT = delta_temperature(v1, float(data))
                    print(f'różnica temperatur: {dT} \nT1 = {voltage_to_temperature(v1, optimal_params1)}, T2 = {voltage_to_temperature(float(data), optimal_params2)} \n czas = {(i-1)/2} s')
                    i += 1


def port_test():
    ports = serial.tools.list_ports.comports()
    serial_inst = serial.Serial()
    port_list = []

    for onePort in ports:
        port_list.append(str(onePort))
        print(str(onePort))

    print(port_list)

def Q_t_h_T() -> None:
    h = [8, 8, 8, 10, 10, 10, 14, 14, 14, 14, 16, 16, 16, 16, 16]
    p = [3, 4, 5, 4, 5, 6, 3, 4, 5, 6, 2, 3, 4, 5, 6]
    t = [4.6, 6.36, 9.06, 6.76, 8.9, 11.6, 3.7, 7.6, 9.06, 11.12, 3.03, 5.12, 7.32, 9.44, 11.28]
    p_odw = [5]
    h_odw = [16]
    t_odw = []
    area = 81e-4
    for i in range(len(p)):
        p[i] = p[i]/area

    fig = plt.figure()
    ax = fig.add_subplot(projection='3d')
    ax.plot(t, p, h, 'o', ms=10)
    ax.plot(t_odw, p_odw, h_odw, 'o', ms=10, c='red')
    ax.set_xlabel('różnica temperatura [K]')
    ax.set_ylabel('strumień ciepła [W/m^2]')
    ax.set_zlabel('wysokosć [cm]')
    plt.show()

def size():
    H = [8, 8, 8, 8, 8, 10, 10, 10, 10, 10, 14, 14, 14, 14, 14, 16, 16]
    L = [14.9, 16.1, 14, 15.8, 17.7, 21.5, 18.8, 17.7, 21, 19, 22.3, 28.2, 27.1, 27, 26.3, 31.95, 30.8]
    x = []
    y = []
    #x = [8, 10, 14, 16]
    #y = [np.average([14.9, 16.1, 14, 15.8, 17.7]), np.average([21.5, 18.8, 17.7, 21, 19]), np.average([22.3, 28.2, 27.1, 27, 26.3]), np.average([31.95, 30.8])]
    #er = [(np.average([14.9, 16.1, 14, 15.8, 17.7])-14), (np.average([21.5, 18.8, 17.7, 21, 19])-17.7), (y[2]-22.5), (y[3]-30.8)]
    for i in range(len(H)):
        x.append(H[i])
        y.append(L[i]/H[i])

    plt.plot(x, y, 'o', ms=10, c='red')
    plt.xlabel('Wysokość (H) [mm]', fontsize=18)
    plt.ylabel('Rozmiar komórek do wysokości (L/H)', fontsize=18)
    plt.ylim(0, 2.5)
    plt.show()


def main() -> None:

    plot_sensor_test()
    #port_listen(3)
    #port_test()
    #Q_t_h_T()
    #size()

    time = read_csv(file_path, 'time')
    dT = read_csv(file_path, 'dT')
    T1 = read_csv(file_path, 'T1')
    T2 = read_csv(file_path, 'T2')
    #plot_delta_temperature(time, (dT, 'różnica temperatury'), (T1, 'temperatura dół'), (T2, 'temperatura góra'))
    plot_answer()

if __name__ == '__main__':
    main()



