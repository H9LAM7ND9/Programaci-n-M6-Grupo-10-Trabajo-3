import numpy as np
import matplotlib.pyplot as plt
import Funciones as fn
import graficas as gr
from matplotlib.widgets import RadioButtons, Slider


# 1. Calibracion del sensor principal de empuje ( Voltaje [V] vs Fuerza [kN ])
voltaje_sensor = np . array([0.0, 1.25, 2.45, 3.80, 5.10])
fuerza_real = np . array([0.0, 15.2, 31.0, 48.5, 65.3])

# 2. Reacciones en la plataforma de lanzamiento ( Coordenadas apoyos y pesos )
# Matriz de geometria estatica ( distancias en m) para el balance de masas
matriz_estatica = np . array([
    [1.0, 1.0, 1.0],  # Suma de fuerzas Z
    [0.0, 1.5, -1.5],  # Momentos en X
    [-2.0, 1.0, 1.0]  # Momentos en Y
])
vector_cargas = np . array([25000.0, 1500.0, -800.0])  # [N, Nm , Nm]

# 3. Datos de Atmosfera Estandar ( Altitud [m] , Temperatura [K] , Presion [Pa ])
h_atm = np . array([0, 2000, 4000, 6000, 8000, 10000, 12000, 14000])
T_atm = np . array([288.15, 275.15, 262.15, 249.15, 236.15, 223.15, 216.65,
                    216.65])
P_atm = np . array([101325, 79501, 61660, 47217, 35651, 26499, 19399, 14170])

# 4. Telemetria de vuelo : Tiempo [s] y Velocidad [m/s]
t_vuelo = np.linspace(0, 60, 1200)  # 20 muestras/s incluyendo ambos extremos


### Apartado 1 ###
fuerza_reaccion = fn.ResolverAp1(matriz_estatica, vector_cargas)

### Apartado 2 ###
m, c = fn.ResolverAp2(voltaje_sensor, fuerza_real)


### Apartado 3 ###
# Tenemos datos de alturas y la temperatura de la atmosfera a esas alturas.
# Tenemos también la altura del cohete en función del tiempo.
# Queremos la temperatura en función del tiempo.
v_vuelo = fn.v(t_vuelo)
altitud_vuelo = fn.altitud_t(t_vuelo)
temperatura_vuelo = fn.temperatura(t_vuelo)

### Apartado 4 ###
# Mach en cada instante (vectorizado). Las raíces de M(t) = M_crítico se
# calculan por bisección en fn.raices_mach cada vez que se mueve el slider.
mach_vuelo = v_vuelo / fn.v_sonido(t_vuelo)

### Apartado 5 ###

aceleracion_vuelo = fn.ResolverAp5(v_vuelo, t_vuelo)
print(aceleracion_vuelo)

### Apartado 6 ###
altitud_integrada = fn.ResolverAp6(v_vuelo, t_vuelo)

### Interfaz ###

fig, ax = plt.subplots(figsize=(12, 7))
fig.subplots_adjust(left=0.3, bottom=0.2)

ax_radio = fig.add_axes([0.01, 0.2, 0.19, 0.45])
ax_radio.set_title("Apartado")

ax_slider = fig.add_axes([0.35, 0.05, 0.45, 0.04])
slider = Slider(ax_slider, "Mach crítico", 0.8, 2.5, valinit=1.2,
                valstep=0.01)

apartados = {
    "Fuerza Reacción": lambda ax: gr.ap1(ax, fuerza_reaccion, apoyos=["Apoyo 1", "Apoyo 2", "Apoyo 3"]),
    "Calibración Motor": lambda ax: gr.ap2(ax, voltaje_sensor, fuerza_real, m, c),
    "Perfil Atmosférico": lambda ax: gr.ap3(ax, t_vuelo, temperatura_vuelo, altitud_vuelo),
    "Régimen Transónico": lambda ax: gr.ap4(
        ax, t_vuelo, mach_vuelo, slider.val,
        fn.raices_mach(slider.val, t_vuelo)),
    "Acelerómetro Virtual": lambda ax: gr.ap5(ax, t_vuelo, aceleracion_vuelo),
    "Altitud Apogeo": lambda ax: gr.ap6(ax, t_vuelo, altitud_integrada),
}
# Usamos funciones lambda para que se almacenen las llamadas a funciones
# y que al llamar ax en la función actualizar se dibuje todo

radio = RadioButtons(ax_radio, list(apartados))


def actualizar(_=None):  # La función se llama inicialmente sin valor
    opcion = radio.value_selected
    ax.clear()  # Limpia la gráfica anterior
    texto = apartados[opcion](ax)
    print(f"\n{opcion}\n{texto}")  # Saca por el terminal los resultados
    x, y, ha, va = gr.posicion_texto[opcion]
    ax.text(x, y, texto, transform=ax.transAxes, ha=ha, va=va,
            bbox=dict(boxstyle="round", facecolor="white", alpha=0.9),
            fontsize=9)
    ax_slider.set_visible(opcion == "Régimen Transónico")
    slider.active = opcion == "Régimen Transónico"
    fig.canvas.draw_idle()


radio.on_clicked(actualizar)
slider.on_changed(actualizar)
actualizar()  # dibuja el apartado 1 al abrir
plt.show()
