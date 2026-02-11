import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Configuración para que se vea bien en el celular
st.set_page_config(page_title="Espectro de diseño NEC", layout="centered")

st.title("Cálculo de Cortante Basal")
st.write("Ingresa los datos de tu edificio en la pestaña superior izquierda.")

# --- ENTRADA DE DATOS (Barra Lateral) ---
with st.sidebar:
    st.header("Datos de la Estructura")
    # Altura del edificio del proyecto
    h_total = st.number_input("Altura total del edificio (m)", value=22.61, step=0.1, help="Hasta 100 m")
    peso_w = st.number_input("Peso sísmico total W (Ton)", value=1000.0)
    
    st.header("Factores de Irregularidad")
    phi_p = st.selectbox("Irregularidad en Planta (φp)", [1.0, 0.9], help="1.0 es regular, 0.9 penaliza")
    phi_e = st.selectbox("Irregularidad en Elevación (φe)", [1.0, 0.9])
    
    st.header("Parámetros de Diseño")
    r_factor = st.slider("Factor de Reducción (R)", 1.0, 8.0, 8.0)
    
    # Selección de Zona Sísmica corregida
    opciones_z = {
        "Zona I (0.15g)": 0.15,
        "Zona II (0.25g)": 0.25,
        "Zona III (0.30g)": 0.30,
        "Zona IV (0.35g)": 0.35,
        "Zona V (0.40g)": 0.40,
        "Zona VI (0.50g)": 0.50
    }
    zona_label = st.selectbox("Factor de Zona (Z)", options=list(opciones_z.keys()), index=4)
    z_zona = opciones_z[zona_label]
    
    tipo_suelo = st.selectbox("Tipo de Suelo", ["A", "B", "C", "D", "E"], index=2)

# --- LÓGICA DE CÁLCULO (NEC-15) ---

# 1. Período Fundamental Ta (Pórticos de Hormigón Armado)
t_a = 0.055 * (h_total**0.9)
t_amax = 1.3 * t_a

# 2. Definición del Espectro
def calcular_espectro(t):
    # Parámetros para Suelo C (Valores NEC-15)
    fa, fd, n, r_suelo = 1.20, 1.11, 2.48, 1.40
    tc = 0.55 * r_suelo * fd / fa
    
    # Sa Elástica
    if t <= tc:
        sa_e = z_zona * 1.0 * fa * n
    else:
        sa_e = z_zona * 1.0 * fa * n * (tc / t)**r_suelo
    
    # Sa Reducida (Diseño)
    r_diseno = r_factor * phi_p * phi_e
    sa_r = max(sa_e / r_diseno, sa_e / 6.0)
    
    return sa_e, sa_r

# Valores calculados
sa_el, sa_red = calcular_espectro(t_a)
v_basal = sa_red * peso_w


# --- RESULTADOS EN PANTALLA ---
st.subheader(f"Resultados para H = {h_total}m")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ta (Seg)", f"{t_a:.3f}")
c2.metric("T máximo (Seg)", f"{t_amax:.3f}")
c3.metric("Sa Diseño", f"{sa_red:.3f}g")
c4.metric("Cortante V", f"{v_basal:.2f} T")


# --- GRÁFICA ---
t_plot = np.linspace(0.01, 3.5, 300)
y_vals = [calcular_espectro(tp) for tp in t_plot]
y_el = [v[0] for v in y_vals]
y_red = [v[1] for v in y_vals]

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(t_plot, y_el, color='black', linestyle='--', label='Espectro Elástico')
ax.plot(t_plot, y_red, color='blue', linewidth=2, label='Espectro Reducido (Diseño)')
ax.scatter([t_a], [sa_red], color='red', s=100, zorder=5, label='Tu Edificio')
ax.set_xlabel("T (s)")
ax.set_ylabel("Sa (g)")
ax.legend()
ax.grid(True, alpha=0.3)

st.pyplot(fig)
st.success(f"El cortante basal es el {(v_basal/peso_w)*100:.1f}% del peso total.")