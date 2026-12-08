import pandas as pd
import plotly.express as px
import streamlit as st

################################
# CARGA DE LOS DATOS
ruta = 'Vehiculos_activos_20261206.csv'
df = pd.read_csv(ruta, low_memory=False)
df.columns = df.columns.str.strip().str.lower()

# Limpieza básica de espacios en las columnas de texto
for col in ['placa', 'clase', 'marca', 'servicio']:
    df[col] = df[col].fillna('SIN DATO').astype(str).str.strip().str.upper()

################################
# CALCULOS

# 1) INDICADOR 1: MARCA CON MÁS VEHÍCULOS + TOP 5 MARCAS
conteo_marcas = (
    df[df['marca'] != 'SIN DATO']
    .groupby('marca')
    .size()
    .reset_index(name='cantidad')
    .sort_values('cantidad', ascending=False)
)
marca_lider = conteo_marcas.iloc[0]['marca'] if not conteo_marcas.empty else 'N/A'
cant_marca_lider = int(conteo_marcas.iloc[0]['cantidad']) if not conteo_marcas.empty else 0
top5_marcas = conteo_marcas.head(5).sort_values('cantidad', ascending=True)

# 2) INDICADOR 2: SERVICIO PREDOMINANTE (PARTICULAR VS PÚBLICO)
conteo_servicio = (
    df.groupby('servicio')
    .size()
    .reset_index(name='cantidad')
    .sort_values('cantidad', ascending=False)
)

# Filtramos PARTICULAR y PÚBLICO (con o sin tilde)
df_serv_comp = conteo_servicio[
    conteo_servicio['servicio'].isin(['PARTICULAR', 'PUBLICO', 'PÚBLICO', 'PRIVADO'])
].copy()
df_serv_comp['servicio'] = df_serv_comp['servicio'].replace({'PUBLICO': 'PÚBLICO'})
df_serv_comp = (
    df_serv_comp.groupby('servicio')['cantidad']
    .sum()
    .reset_index()
    .sort_values('cantidad', ascending=False)
)

servicio_lider = df_serv_comp.iloc[0]['servicio'] if not df_serv_comp.empty else 'N/A'
cant_servicio_lider = int(df_serv_comp.iloc[0]['cantidad']) if not df_serv_comp.empty else 0

# 3) INDICADOR 3: AUTOMÓVIL VS MOTOCICLETA
df_auto_moto = df[
    df['clase'].isin(['AUTOMOVIL', 'AUTOMÓVIL', 'MOTOCICLETA', 'MOTO'])
].copy()
df_auto_moto['grupo_clase'] = df_auto_moto['clase'].replace({
    'AUTOMOVIL': 'AUTOMÓVIL',
    'MOTO': 'MOTOCICLETA',
})

conteo_auto_moto = (
    df_auto_moto.groupby('grupo_clase')
    .size()
    .reset_index(name='cantidad')
    .sort_values('cantidad', ascending=False)
)

cant_auto = int(
    conteo_auto_moto.loc[conteo_auto_moto['grupo_clase'] == 'AUTOMÓVIL', 'cantidad'].sum()
)
cant_moto = int(
    conteo_auto_moto.loc[conteo_auto_moto['grupo_clase'] == 'MOTOCICLETA', 'cantidad'].sum()
)
clase_lider = 'AUTOMÓVIL' if cant_auto >= cant_moto else 'MOTOCICLETA'
cant_clase_lider = max(cant_auto, cant_moto)

################################
# VISUALIZACION

st.set_page_config(page_title='Vehículos Activos', layout='wide')

st.title('Análisis del Parque Automotor de Vehículos Activos')
st.caption(
    'Fuente: Vehículos Activos — Portal Nacional de Datos Abiertos de Colombia.'
)
st.markdown(
    '¿Cuál es la marca con mayor número de vehículos activos, '
    'qué tipo de servicio predomina (particular o público) y qué clase tiene mayor presencia '
    'entre automóvil y motocicleta?'
)

# 3 INDICADORES PRINCIPALES
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        label='1. Marca con más vehículos',
        value=marca_lider,
        delta=f'{cant_marca_lider:,} vehículos',
    )
with col2:
    st.metric(
        label='2. Servicio predominante',
        value=servicio_lider,
        delta=f'{cant_servicio_lider:,} vehículos',
    )
with col3:
    st.metric(
        label='3. Mayor uso (Auto vs. Moto)',
        value=clase_lider,
        delta=f'{cant_clase_lider:,} vehículos',
    )

# GRÁFICOS DETALLADOS PARA CADA INDICADOR
g1, g2, g3 = st.columns(3)

with g1:
    fig_marcas = px.bar(
        top5_marcas,
        x='cantidad',
        y='marca',
        orientation='h',
        text_auto=True,
        title='Top 5 marcas con más vehículos',
        labels={'cantidad': 'Cantidad de vehículos', 'marca': 'Marca'},
    )
    st.plotly_chart(fig_marcas, use_container_width=True)

with g2:
    fig_servicio = px.bar(
        df_serv_comp.sort_values('cantidad', ascending=True),
        x='cantidad',
        y='servicio',
        orientation='h',
        text_auto=True,
        title='Comparación: Servicio Particular vs. Público',
        labels={'cantidad': 'Cantidad de vehículos', 'servicio': 'Tipo de servicio'},
    )
    st.plotly_chart(fig_servicio, use_container_width=True)

with g3:
    fig_automoto = px.bar(
        conteo_auto_moto.sort_values('cantidad', ascending=True),
        x='cantidad',
        y='grupo_clase',
        orientation='h',
        text_auto=True,
        title='Comparación: Automóvil vs. Motocicleta',
        labels={'cantidad': 'Cantidad de vehículos', 'grupo_clase': 'Clase de vehículo'},
    )
    st.plotly_chart(fig_automoto, use_container_width=True)

# EXPLORACIÓN DEL INVENTARIO
st.subheader('Explorar vehículos activos')
tab1, tab2 = st.tabs(['Consultar por marca', 'Resumen por clase de vehículo'])

with tab1:
    marcas = sorted(df['marca'].unique().tolist())
    marca_sel = st.selectbox('Marca del vehículo', ['Todas'] + marcas)

    vehiculos = df.copy()
    if marca_sel != 'Todas':
        vehiculos = vehiculos[vehiculos['marca'] == marca_sel]

    if vehiculos.empty:
        st.info('No hay vehículos registrados para la marca seleccionada.')
    else:
        tabla_vehiculos = vehiculos[['placa', 'clase', 'marca', 'modelo', 'servicio', 'cilindraje']].copy()
        tabla_vehiculos.columns = ['Placa', 'Clase', 'Marca', 'Modelo', 'Servicio', 'Cilindraje']
        st.dataframe(tabla_vehiculos, hide_index=True, use_container_width=True)

with tab2:
    resumen_clase = (
        df.groupby('clase')
        .size()
        .reset_index(name='cantidad')
        .sort_values('cantidad', ascending=False)
    )
    resumen_clase.columns = ['Clase de vehículo', 'Cantidad de vehículos']
    st.dataframe(resumen_clase, hide_index=True, use_container_width=True)