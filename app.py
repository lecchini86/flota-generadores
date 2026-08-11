import streamlit as st
import pandas as pd

st.title("⚡ Panel de Control - Flota de Generadores")
st.subheader("Gestión y estado de equipos en tiempo real")
st.write("Bienvenido a la aplicación web de gestión de flota de Mayvi.")

# Cargar los datos desde el CSV
df = pd.read_csv("flota_generadores.csv")

# Menú lateral
st.sidebar.header("🔍 Filtros de Búsqueda")
busqueda = st.sidebar.text_input("Buscar equipo por nombre o ubicación:")
estado_seleccionado = st.sidebar.selectbox(
    "Selecciona el estado:",
    ["Todos"] + list(df["Estado"].unique())
)

columnas_disponibles = list(df.columns)
columnas_seleccionadas = st.sidebar.multiselect(
    "Selecciona las columnas a mostrar:",
    columnas_disponibles,
    default=["nombre", "Potencia", "Estado", "Ubicación"]
)

# Menú lateral - Agregar
st.sidebar.markdown("---")
st.sidebar.header("➕ Agregar Nuevo Generador")
with st.sidebar.form("formulario_nuevo_equipo", clear_on_submit=True):
    nuevo_nombre = st.text_input("Nombre del Equipo:")
    nueva_potencia = st.text_input("Potencia (ej: 150Kva):")
    nuevo_estado = st.selectbox("Estado inicial:", ["Apagado", "Encendido", "En Mantenimiento"])
    nueva_ubicacion = st.text_input("Ubicación:")
    boton_guardar = st.form_submit_button("💾 Guardar Equipo")

if boton_guardar:
    if nuevo_nombre and nueva_potencia and nueva_ubicacion:
        nuevo_registro = pd.DataFrame([{
            "nombre": nuevo_nombre,
            "Potencia": nueva_potencia,
            "Estado": nuevo_estado,
            "Ubicación": nueva_ubicacion
        }])
        df = pd.concat([df, nuevo_registro], ignore_index=True)
        df.to_csv("flota_generadores.csv", index=False)
        st.sidebar.success(f"¡Equipo '{nuevo_nombre}' guardado exitosamente!")
    else:
        st.sidebar.error("Por favor completa todos los campos.")

# Menú lateral - Eliminar
st.sidebar.markdown("---")
st.sidebar.header("🗑️ Eliminar Generador")
equipo_a_eliminar = st.sidebar.selectbox(
    "Selecciona el equipo a eliminar:",
    ["Ninguno"] + list(df["nombre"].unique())
)
if st.sidebar.button("❌ Eliminar Equipo"):
    if equipo_a_eliminar != "Ninguno":
        df = df[df["nombre"] != equipo_a_eliminar]
        df.to_csv("flota_generadores.csv", index=False)
        st.sidebar.success(f"¡Equipo '{equipo_a_eliminar}' eliminado!")
    else:
        st.sidebar.warning("Selecciona un equipo válido.")

# Menú lateral - Service
st.sidebar.markdown("---")
st.sidebar.header("🛠️ Registrar Service")
with st.sidebar.form("form_service", clear_on_submit=True):
    equipo_service = st.selectbox("Selecciona equipo:", df["nombre"].unique())
    fecha_service = st.date_input("Fecha del service:")
    detalle_trabajo = st.text_input("Trabajo realizado:")
    guardar_service = st.form_submit_button("📝 Guardar Registro")

if guardar_service:
    if detalle_trabajo:
        nuevo_service = pd.DataFrame([{
            "Equipo": equipo_service,
            "Fecha": fecha_service,
            "Detalle": detalle_trabajo
        }])
        import os
        header_necesario = not os.path.exists("historial_mantenimiento.csv")
        nuevo_service.to_csv("historial_mantenimiento.csv", mode="a", header=header_necesario, index=False)
        st.sidebar.success(f"¡Service registrado para {equipo_service}!")
    else:
        st.sidebar.error("Ingresa el detalle del trabajo.")

# Aplicar Filtros
df_filtrado = df.copy()
if busqueda:
    df_filtrado = df_filtrado[
        df_filtrado["nombre"].astype(str).str.contains(busqueda, case=False, na=False) |
        df_filtrado["Ubicación"].astype(str).str.contains(busqueda, case=False, na=False)
    ]
if estado_seleccionado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Estado"] == estado_seleccionado]

# Métricas Principales (KPIs)
col1, col2 = st.columns(2)
col1.metric("Total de Equipos", len(df_filtrado))
df_filtrado["Potencia_Num"] = df_filtrado["Potencia"].astype(str).str.extract(r"(\d+)").astype(float)
potencia_total = df_filtrado["Potencia_Num"].sum()
col2.metric("Potencia Total", f"{potencia_total:.0f} kVA")

# NUEVA SECCIÓN: Tarjetas Visuales de Estado
st.markdown("---")
st.write("### 🟢 Tarjetas de Estado por Equipo")
cols = st.columns(3)
for i, row in df_filtrado.iterrows():
    col_index = i % 3
    estado = row["Estado"]
    if estado == "Encendido":
        cols[col_index].success(f"**{row['nombre']}**\n\n⚡ {row['Potencia']} | 🟢 {estado}\n\n📍 {row['Ubicación']}")
    elif estado == "En Mantenimiento":
        cols[col_index].warning(f"**{row['nombre']}**\n\n⚡ {row['Potencia']} | 🟡 {estado}\n\n📍 {row['Ubicación']}")
    else:
        cols[col_index].error(f"**{row['nombre']}**\n\n⚡ {row['Potencia']} | 🔴 {estado}\n\n📍 {row['Ubicación']}")

# Alertas Mantenimiento
st.markdown("---")
st.write("### ⚠️ Alertas de Mantenimiento Requerido")
if "Horas_Para_Service" in df_filtrado.columns:
    equipos_alerta = df_filtrado[df_filtrado["Horas_Para_Service"] < 230]
    if not equipos_alerta.empty:
        st.warning(f"¡Atención! Hay {len(equipos_alerta)} equipo(s) con menos de 230 hs para el próximo service.")
        st.dataframe(equipos_alerta[["nombre", "Ubicación", "Horas_Para_Service"]])
    else:
        st.success("✅ Todos los equipos están al día.")

# Tabla de datos
st.write(f"### 📋 Lista de Generadores ({estado_seleccionado})")
st.dataframe(df_filtrado[columnas_seleccionadas])

# Botones Descarga
csv_datos = df_filtrado[columnas_seleccionadas].to_csv(index=False).encode('utf-8')
st.download_button(label="📥 Descargar Reporte Filtrado (CSV)", data=csv_datos, file_name="reporte_flota.csv", mime="text/csv")

import io
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
    df_filtrado[columnas_seleccionadas].to_excel(writer, index=False, sheet_name='flota')
st.download_button(label="📊 Descargar Reporte Filtrado (Excel)", data=buffer.getvalue(), file_name="reporte_flota.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# Gráficos e Historial
st.write("### 📊 Cantidad de Equipos por Estado")
conteo_estados = df_filtrado["Estado"].value_counts()
st.bar_chart(conteo_estados)

st.markdown("---")
st.write("### 📜 Historial de Mantenimientos")
try:
    df_historial = pd.read_csv("historial_mantenimiento.csv")
    st.dataframe(df_historial)
except FileNotFoundError:
    st.info("Aún no hay registros de mantenimiento guardados.")
