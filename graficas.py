import numpy as np
from matplotlib.widgets import Slider
import matplotlib.pyplot as plt

# Para la "x" de la gráfica


def ap1(ax, fuerza_reaccion, apoyos):
    barras = ax.bar(apoyos, fuerza_reaccion)
    ax.bar_label(barras, fmt="%.0f N")
    ax.set_ylabel("Fuerza de reacción (N)")
    ax.set_title("Fuerza recibida por cada apoyo")
    ax.margins(y=0.25)  # hueco para el texto
    return "\n".join(f"{a}: {f:.0f} N" for a, f in zip(apoyos, fuerza_reaccion))


def ap2(ax, voltaje_sensor, fuerza_real, m, c):
    ax.scatter(voltaje_sensor, fuerza_real, color="red", label="Datos",)
    ax.plot(voltaje_sensor, m * voltaje_sensor + c, label="Ajuste")
    ax.set_xlabel("Voltaje (V)")
    ax.set_ylabel("Fuerza (kN)")
    ax.set_title("Calibración del sensor")
    ax.legend(loc="lower right")
    ax.grid(True, alpha=0.3)
    return (
        f"F = {m:.3f}·V {c:+.3f}\n"
        f"la ordenada indica un sesgo de {abs(c):.3f}kN "
    )


def ap3(ax, t_vuelo, temperatura_vuelo, altitud_vuelo):
    ax.plot(t_vuelo, temperatura_vuelo, color="tab:orange")
    ax.set_title("Apartado 3: temperatura ambiente durante el vuelo")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Temperatura (K)")
    ax.grid(True, alpha=0.3)
    return (
        f"T final: {temperatura_vuelo[-1]:.2f} K a "
        f"{altitud_vuelo[-1]:.0f} m\n"
        "El perfil se enfría con la altitud hasta alcanzar la zona isotérmica\n"
        "del modelo; sobre 14 km se mantiene la última temperatura tabulada."
    )


def ap4(ax, t_vuelo, mach_vuelo, mach_critico, raices):
    """Dibuja Mach(t), el Mach crítico y las raíces obtenidas por bisección."""
    ax.plot(t_vuelo, mach_vuelo, label="Mach(t)")
    ax.axhline(mach_critico, color="red", linestyle="--",
               label=f"Mach crítico = {mach_critico:.2f}")

    if raices.size:
        ax.scatter(raices, np.full(raices.shape, mach_critico),
                   color="black", zorder=3, label="Raíces (bisección)")
        resultado = (
            f"Tiempo 1er cruce = {raices[0]:.4f} s\n"
            f"Tiempo 2do cruce = {raices[1]:.4f} s\n"
            f"Mach {mach_critico:.2f} se supera durante "
            f"{raices[1] - raices[0]:.2f} s.\n"
            "El cohete cruza ese Mach al acelerar y de nuevo al frenar."
        )
    else:
        resultado = (
            f"No alcanza Mach {mach_critico:.2f}; "
            f"el máximo es {np.max(mach_vuelo):.3f}.\n"
            "El perfil no llega al Mach objetivo durante el vuelo simulado."
        )

    ax.set_title("Apartado 4: búsqueda del régimen transónico")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Número de Mach")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")
    return resultado


def ap5(ax, t_vuelo, aceleracion_vuelo):
    ax.plot(t_vuelo, aceleracion_vuelo, color="tab:green")
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_title("Apartado 5: aceleración longitudinal")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Aceleración (m/s²)")
    ax.grid(True, alpha=0.3)
    indice_maximo = int(np.argmax(aceleracion_vuelo))
    indice_minimo = int(np.argmin(aceleracion_vuelo))
    return (
        f"Aceleración máxima: {aceleracion_vuelo[indice_maximo]:.3f} m/s² "
        f"en t = {t_vuelo[indice_maximo]:.2f} s\n"
        f"Aceleración mínima: {aceleracion_vuelo[indice_minimo]:.3f} m/s² "
        f"en t = {t_vuelo[indice_minimo]:.2f} s\n"
        "La aceleración positiva aumenta la velocidad; la negativa indica "
        "desaceleración."
    )


def ap6(ax, t_vuelo, altitud_integrada):
    ax.plot(t_vuelo, altitud_integrada, color="tab:purple")
    ax.set_title("Apartado 6: altitud integrada")
    ax.set_xlabel("Tiempo (s)")
    ax.set_ylabel("Altitud (m)")
    ax.grid(True, alpha=0.3)
    return (
        f"Altitud a los {t_vuelo[-1]:.0f} s: "
        f"{altitud_integrada[-1]:.2f} m\n"
        "La integral de la velocidad da la distancia recorrida\n"
        "y, aquí, la altitud ganada desde el lanzamiento."
    )

# Diccionario para establecer la posición del texto en cada gráfica
# Posición del cuadro de texto en cada vista: (x, y, alineación horizontal, vertical)


posicion_texto = {
    "Fuerza Reacción":      (0.02, 0.98, "left",   "top"),
    "Calibración Motor":    (0.02, 0.98, "left",   "top"),
    "Perfil Atmosférico":   (0.98, 0.98, "right",  "top"),
    "Régimen Transónico":   (0.50, 0.04, "center", "bottom"),
    "Acelerómetro Virtual": (0.98, 0.98, "right",  "top"),
    "Altitud Apogeo":       (0.02, 0.98, "left",   "top"),
}
