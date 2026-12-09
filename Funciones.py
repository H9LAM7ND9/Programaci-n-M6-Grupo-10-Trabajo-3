import numpy as np
from numpy.linalg import solve

h_atm = np . array([0, 2000, 4000, 6000, 8000, 10000, 12000, 14000])
T_atm = np . array([288.15, 275.15, 262.15, 249.15, 236.15, 223.15, 216.65,
                    216.65])

# Constantes

gamma = 1.4
R_aire = 287.0
mach_critico = 1.2


def ResolverAp1(matriz_estatica, vector_cargas):
    """Función que llama a "solve" para resaolver el sistema lineal

    Args:
        matriz_estatica (ndarray): coordenadas de apoyos y pesos
        vector_cargas (ndarray): en Newtons y Newtons/metro

    Returns:
        ndarray: solución del sistema lineal
    """
    return solve(matriz_estatica, vector_cargas)


def ResolverAp2(voltaje_sensor, fuerza_real):
    """Función que llama a "polyfit" para calcular los parámetros de la recta
    que mejor aproxima unos puntos

    Args:
        voltaje_sensor (ndarray): Voltaje emitido por el sensor
        fuerza_real (ndarray): Fuerza detectada

    Returns:
        m (integer): pendiente
        c (integer): ordenada en el origen 
    """
    m, c = np.polyfit(voltaje_sensor, fuerza_real, 1)
    return m, c


def ResolverAp5(v_vuelo, t_vuelo):
    """Función que llama a "gradient" para aplicar la derivación numérica y
      calcular la aceleración

    Args:
        v_vuelo (ndarray): velocidad
        t_vuelo (ndarray): tiempo

    Returns:
        ndarray: valor de la aceleración en función del tiempo
    """
    return np.gradient(v_vuelo, t_vuelo, edge_order=2)


def ResolverAp6(v_vuelo, t_vuelo):
    """Función que llama a "concatenate" para hacer integración numérica
    y calcular la altitud

    Args:
        v_vuelo (ndarray): velocidad
        t_vuelo (ndarray): tiempo

    Returns:
        ndarray: valor de la altura en función del tiempo
    """
    return np.concatenate((
        [0.0],
        np.cumsum(0.5 * (v_vuelo[:-1] + v_vuelo[1:]) * np.diff(t_vuelo)),
    ))


def v_sonido(t):                     # ahora es una función de t
    return np.sqrt(gamma * R_aire * temperatura(t))


def biseccion(f, a, b, tol=1e-6, itmax=100):
    """Método de bisección para hallar una raíz de f en [a, b].

    Requiere que f(a) y f(b) tengan signo opuesto.
    Se detiene cuando |f(c)| < tol o al alcanzar itmax iteraciones.

    Returns:
        c (float): raíz aproximada
        res (float): residuo f(c)
        it (int): iteraciones realizadas
    """
    if f(a) * f(b) > 0:
        raise ValueError("f(a) y f(b) deben tener signo opuesto")

    for it in range(itmax):
        c = (a + b) / 2  # Punto medio del intervalo

        if f(a) * f(c) < 0:  # la raíz está en [a, c]
            b = c
        else:  # la raíz está en [c, b]
            a = c

        res = f(c)
        if abs(res) < tol:
            break

    return c, res, it


def v(t):
    return 800 * np.sin(np.pi * t / 60) * np.exp(-0.02 * t)


def altitud_t(t):
    """Altitud del cohete [m]: h(t) = 300·t (aproximación lineal del enunciado)."""
    return 300 * np.asarray(t)


def temperatura(t):
    """Temperatura ambiente [K] a la altitud del cohete en el instante t.

    Interpola linealmente la tabla ISA. Por encima de 14 km (fin de la tabla)
    np.interp mantiene el último valor, 216.65 K, que es físicamente correcto
    porque la estratosfera baja es isoterma.
    """
    return np.interp(altitud_t(t), h_atm, T_atm)


def f_t(t, mach_critico):
    """Función residual M(t) - M_crítico, cuya raíz es el instante buscado."""
    return (v(t) / v_sonido(t)) - mach_critico


def raices_mach(mach_critico, t_vuelo, tol=1e-6, itmax=100):
    """Instantes en que el cohete alcanza el Mach crítico (por bisección).

    M(t) sube hasta un máximo y luego baja, y M(0) = M(60) = 0 < M_crítico,
    así que f(t) = M(t) - M_crítico tiene el MISMO signo en los extremos del
    vuelo y la bisección no funciona sobre [0, 60]. Se parte el vuelo en el
    instante del máximo de Mach: en cada tramo f es monótona y cambia de signo
    una sola vez:
        - [0, t_max]  -> raíz de subida (el cohete acelera hasta M_crítico)
        - [t_max, 60] -> raíz de bajada (el cohete frena y baja de M_crítico)
    Si el Mach máximo no llega a M_crítico no hay raíces.

    Returns:
        np.array con 0 o 2 raíces [t_subida, t_bajada] en segundos.
    """
    def f(t):
        return f_t(t, mach_critico)

    # instante del Mach máximo
    t_max = t_vuelo[np.argmax(f_t(t_vuelo, mach_critico))]
    if f_t(t_max, mach_critico) <= 0:  # nunca se alcanza el Mach crítico
        return np.array([])

    t_subida, _, _ = biseccion(f, t_vuelo[0], t_max, tol, itmax)
    t_bajada, _, _ = biseccion(f, t_max, t_vuelo[-1], tol, itmax)
    return np.array([t_subida, t_bajada])
