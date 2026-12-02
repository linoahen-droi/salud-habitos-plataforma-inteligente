r"""Plataforma web inteligente de Salud & Hábitos con Login y Panel Analítico.

Ejecutar:
    .\.venv\Scripts\python.exe -m streamlit run app_streamlit.py

Integra POO, paradigma funcional y lógico, Pandas, NumPy, Matplotlib,
Streamlit y un asistente con voz que explica el panel y el código.
"""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import tempfile

import altair as alt
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html as componente_html

from main import RUTA_DATASET, inicializar_datos
from src.analisis.asistente import construir_contexto, responder, resumen_plataforma, sugerencias
from src.analisis.estadisticas_np import calcular_metricas_salud, proyectar_mejora
from src.analisis.procesador_pd import (
    enriquecer_dataframe,
    filtrar_dataframe,
    resumen_por_ocupacion,
    resumen_por_sexo,
    tabla_cumplimiento_habitos,
)
from src.analisis.recomendador import InformeSaludCohorte, evaluar_persona, perfiles_a_dataframe
from src.auth.gestor_usuarios import GestorUsuarios, UsuarioSesion
from src.datos.cargador import generar_dataset_ejemplo
from src.modelos.persona import CATEGORIAS_HABITO, NOMBRES_HABITO_ES, Persona, RegistroDiario
from src.paradigmas.funcional import calcular_resumen_reduce
from src.paradigmas.logico import MotorInferenciaSalud
from src.paradigmas.pedidos import Cliente, Pedido, Producto, aplicarDescuento, calcularTotalPagado, obtenerNombresCliente
from src.utils.logging_config import configurar_logging
from src.visualizacion.graficos import generar_graficos
from src.visualizacion.tablas import exportar_reportes, formatear_diagnostico


configurar_logging()
st.set_page_config(page_title="Salud & Hábitos · Plataforma Inteligente", page_icon="🌱", layout="wide")

AZUL = "#1D4ED8"
CIAN = "#0891B2"
VERDE = "#16A34A"
AMARILLO = "#F59E0B"
ROJO = "#DC2626"
NAVY = "#0F172A"
SLATE = "#64748B"
BORDE = "#E2E8F0"

COLORES_ESTADO = {"SALUDABLE": VERDE, "ESTABLE": AZUL, "EN RIESGO": AMARILLO, "CRÍTICO": ROJO}
COLOR_RIESGO = {"BAJO": VERDE, "MODERADO": AZUL, "ALTO": AMARILLO, "CRÍTICO": ROJO}
ESCALA_ESTADO = alt.Scale(domain=list(COLORES_ESTADO), range=[COLORES_ESTADO[k] for k in COLORES_ESTADO])
ESCALA_RIESGO = alt.Scale(domain=list(COLOR_RIESGO), range=[COLOR_RIESGO[k] for k in COLOR_RIESGO])

ESTILO = f"""
<style>
.stApp {{ background:linear-gradient(180deg,#F8FAFC,#EEF2FF); }}
.block-container {{ padding:1.4rem 2.2rem 3rem; max-width:1560px; }}
.hero {{ background:linear-gradient(120deg,#0F172A,#1D4ED8 60%,#0891B2); color:#fff;
  padding:1.7rem 2rem; border-radius:20px; position:relative; overflow:hidden;
  box-shadow:0 22px 45px -24px rgba(29,78,216,.75); }}
.hero::after {{ content:""; position:absolute; right:-70px; top:-110px; width:280px; height:280px;
  border-radius:50%; background:rgba(255,255,255,.07); }}
.hero h1 {{ font-size:2rem; font-weight:760; letter-spacing:-.03em; margin:.4rem 0; }}
.hero h1 span {{ color:#93C5FD; }}
.hero p {{ color:#DBEAFE; max-width:820px; line-height:1.6; }}
.brand {{ display:flex; align-items:center; gap:.7rem; padding:.5rem .2rem .9rem; }}
.brand-mark {{ width:38px; height:38px; border-radius:11px; background:linear-gradient(135deg,{AZUL},{CIAN});
  color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800; }}
.brand strong {{ display:block; color:{NAVY}; font-size:1.05rem; }}
.brand small {{ display:block; color:{SLATE}; font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; }}
.user-card {{ background:#fff; border:1px solid {BORDE}; border-left:4px solid {VERDE};
  border-radius:12px; padding:.7rem .9rem; margin-bottom:.8rem; }}
.user-card strong {{ display:block; color:{NAVY}; font-size:.92rem; }}
.user-card span {{ font-size:.76rem; color:{SLATE}; }}
.kpi {{ background:#fff; border:1px solid {BORDE}; border-left:4px solid var(--accent);
  border-radius:14px; padding:1rem; box-shadow:0 10px 24px -18px rgba(15,23,42,.45); height:100%; }}
.kpi-label {{ font-size:.69rem; font-weight:750; letter-spacing:.08em; text-transform:uppercase; color:{SLATE}; }}
.kpi-value {{ font-size:1.7rem; font-weight:760; color:{NAVY}; margin-top:.4rem; }}
.kpi-note {{ font-size:.74rem; color:{SLATE}; }}
.seccion {{ margin:.4rem 0 1rem; }}
.seccion h2 {{ font-size:1.15rem; color:{NAVY}; margin:0 0 .2rem; }}
.seccion p {{ font-size:.85rem; color:{SLATE}; margin:0; }}
.insight {{ background:#F8FAFC; border:1px solid {BORDE}; border-left:4px solid var(--accent);
  border-radius:10px; padding:.75rem .95rem; margin-bottom:.55rem; font-size:.88rem; color:#334155; }}
.pill {{ display:inline-block; padding:.2rem .6rem; border-radius:99px; font-size:.7rem; font-weight:700;
  background:var(--pill-soft); color:var(--pill); }}
.gauge {{ background:#fff; border:1px solid {BORDE}; border-radius:14px; padding:1rem 1.2rem; }}
.gauge-top {{ display:flex; justify-content:space-between; font-size:.82rem; color:{SLATE}; }}
.gauge-top strong {{ color:{NAVY}; }}
.gauge-track {{ height:9px; background:#E2E8F0; border-radius:99px; margin-top:.7rem; overflow:hidden; }}
.gauge-fill {{ height:100%; border-radius:99px; }}
.accion {{ background:#fff; border:1px solid {BORDE}; border-radius:12px; padding:.85rem 1rem; margin-bottom:.6rem; }}
.accion-head {{ display:flex; justify-content:space-between; gap:1rem; align-items:center; }}
.accion-titulo {{ font-weight:700; color:{NAVY}; font-size:.92rem; }}
.accion-impacto {{ font-size:.8rem; font-weight:750; color:{VERDE}; white-space:nowrap; }}
.accion-desc {{ font-size:.82rem; color:{SLATE}; margin-top:.35rem; }}
.demo-card {{ background:#fff; border:1px solid var(--c); border-left:5px solid var(--c);
  border-radius:13px; padding:.7rem .9rem; display:flex; align-items:center; gap:.8rem; margin-bottom:.6rem;
  transition:transform .2s, box-shadow .2s; }}
.demo-card:hover {{ transform:translateY(-3px); box-shadow:0 12px 24px -14px rgba(15,23,42,.4); }}
.demo-icon {{ width:38px; height:38px; border-radius:11px; background:var(--c); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:1.2rem; }}
.demo-info strong {{ display:block; color:{NAVY}; }}
.demo-info span {{ font-size:.78rem; color:{SLATE}; }}
.chat-bubble {{ background:#fff; border:1px solid {BORDE}; border-radius:13px; padding:.75rem 1rem; margin-bottom:.6rem; font-size:.88rem; }}
.chat-bubble.usuario {{ background:#EFF6FF; border-color:#BFDBFE; margin-left:12%; }}
.chat-bubble.asistente {{ margin-right:12%; border-left:4px solid {CIAN}; }}
.codigo-card {{ background:#0F172A; color:#E2E8F0; border-radius:12px; padding:1rem; font-size:.82rem;
  font-family:Consolas,monospace; white-space:pre-wrap; }}
.footer {{ text-align:center; color:{SLATE}; font-size:.75rem; padding:1.4rem 0; }}
[data-testid="stMetric"] {{ background:#fff; border:1px solid {BORDE}; border-radius:12px; padding:.7rem .9rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.35rem; background:#EEF2FF; padding:.4rem; border-radius:13px; }}
.stTabs [data-baseweb="tab"] {{ border-radius:9px; padding:.48rem .85rem; font-weight:650; }}
.stTabs [aria-selected="true"] {{ background:#fff !important; color:{AZUL} !important; }}
section[data-testid="stSidebar"] {{ background:linear-gradient(180deg,#F1F5F9,#fff); border-right:1px solid {BORDE}; }}
</style>
"""


def _cargar(ruta, regenerar: bool = False) -> None:
    """Carga o regenera el dataset y guarda los objetos en la sesión."""
    ruta_csv = Path(ruta)
    if regenerar or not ruta_csv.exists():
        generar_dataset_ejemplo(ruta_csv, 120, 42)
    df_raw, portafolio, reporte = cargar_csv_salud_local(ruta_csv)
    df = enriquecer_dataframe(df_raw)
    motor = MotorInferenciaSalud()
    diagnosticos = motor.diagnosticar_lote(portafolio.personas)
    from src.analisis.recomendador import evaluar_cohorte
    informe = evaluar_cohorte(portafolio.personas, df)
    st.session_state.update({
        "df": df, "portafolio": portafolio, "reporte": reporte, "motor": motor,
        "diagnosticos": diagnosticos, "informe": informe, "ruta_activa": str(ruta_csv),
    })


def cargar_csv_salud_local(ruta):
    """Importación diferida del cargador."""
    from src.datos.cargador import cargar_csv_salud
    return cargar_csv_salud(ruta)


def _hero(subtitulo: str = "") -> None:
    st.html(
        '<div class="hero"><h1>🌱 Salud &amp; Hábitos <span>|</span> Plataforma Inteligente</h1>'
        '<p>Analiza tus hábitos diarios, detecta riesgos y recibe un plan de mejora '
        'personalizado con Python multiparadigma e inteligencia artificial.</p></div>' + subtitulo
    )


def _seccion(titulo: str, descripcion: str = "") -> None:
    st.html(f'<div class="seccion"><h2>{titulo}</h2><p>{descripcion}</p></div>')


def _pill(texto: str, color: str, suave: str) -> str:
    return f'<span class="pill" style="--pill:{color};--pill-soft:{suave}">{texto}</span>'


def _kpi(label: str, valor: str, nota: str, color: str, suave: str) -> str:
    return (
        f'<div class="kpi" style="--accent:{color};">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value" style="color:{suave};">{valor}</div>'
        f'<div class="kpi-note">{nota}</div></div>'
    )


def _gauge(puntaje: float, nivel: str) -> str:
    color = COLOR_RIESGO[nivel]
    return (
        f'<div class="gauge"><div class="gauge-top"><span>Riesgo de hábitos</span>'
        f'<strong>{puntaje:.1f}/100 · {nivel}</strong></div>'
        f'<div class="gauge-track"><div class="gauge-fill" style="width:{puntaje}%;background:{color};"></div></div></div>'
    )


def _grafico_donut(df: pd.DataFrame) -> alt.Chart:
    conteo = df["estado_habitos"].value_counts().reset_index()
    conteo.columns = ["estado", "cantidad"]
    return (
        alt.Chart(conteo).mark_arc(innerRadius=62, outerRadius=104, stroke="white", strokeWidth=3)
        .encode(
            theta=alt.Theta("cantidad:Q"),
            color=alt.Color("estado:N", scale=ESCALA_ESTADO, legend=alt.Legend(title=None, orient="bottom")),
            tooltip=[alt.Tooltip("estado:N", title="Estado"), alt.Tooltip("cantidad:Q", title="Personas")],
        ).properties(height=250, title="Salud por hábitos")
    )


def _grafico_habitos(tabla: pd.DataFrame) -> alt.LayerChart:
    base = alt.Chart(tabla).encode(
        x=alt.X("cumplimiento_promedio_pct:Q", title="Cumplimiento (%)"),
        y=alt.Y("habito:N", sort="-x", title=None),
        tooltip=[alt.Tooltip("habito:N", title="Hábito"), alt.Tooltip("cumplimiento_promedio_pct:Q", title="%", format=".1f")],
    )
    barras = base.mark_bar(color=AZUL, cornerRadiusEnd=4, height=18).properties(height=280)
    textos = base.mark_text(align="left", dx=4, color="#475569").encode(text=alt.Text("cumplimiento_promedio_pct:Q", format=".0f"))
    return alt.layer(barras, textos).properties(title="Cumplimiento promedio por hábito")


def _grafico_dispersion(df: pd.DataFrame) -> alt.Chart:
    return (
        alt.Chart(df).mark_circle(size=75, opacity=.8, stroke="white", strokeWidth=.7)
        .encode(
            x=alt.X("horas_sueno:Q", title="Horas de sueño"),
            y=alt.Y("minutos_actividad:Q", title="Minutos de actividad"),
            color=alt.Color("estado_habitos:N", scale=ESCALA_ESTADO, legend=alt.Legend(title=None, orient="bottom")),
            tooltip=["nombre:N", "horas_sueno:Q", "minutos_actividad:Q", "estado_habitos:N"],
        ).properties(height=280, title="Sueño vs actividad")
    )


def _grafico_riesgo(informe: InformeSaludCohorte) -> alt.LayerChart:
    niveles = ["BAJO", "MODERADO", "ALTO", "CRÍTICO"]
    datos = pd.DataFrame({"nivel": niveles, "cantidad": [informe.distribucion.get(n, 0) for n in niveles]})
    barras = (
        alt.Chart(datos).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
        .encode(
            x=alt.X("nivel:N", sort=niveles, title=None),
            y=alt.Y("cantidad:Q", title="Personas"),
            color=alt.Color("nivel:N", scale=ESCALA_RIESGO, legend=None),
            tooltip=["nivel:N", "cantidad:Q"],
        ).properties(height=250, title="Personas por nivel de riesgo")
    )
    return alt.layer(barras, barras.mark_text(align="center", dy=-8).encode(text=alt.Text("cantidad:Q")))


def _grafico_proyeccion(proy: dict) -> alt.Chart:
    datos = pd.DataFrame({"semana": proy["semanas"] * 2, "serie": ["Proyección"]*len(proy["semanas"])+["Meta 75"]*len(proy["semanas"]), "puntaje": proy["proyectado"]+proy["meta"]})
    return (
        alt.Chart(datos).mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X("semana:O", title="Semana"), y=alt.Y("puntaje:Q", title="Puntaje"),
            color=alt.Color("serie:N", scale=alt.Scale(domain=["Proyección", "Meta 75"], range=[VERDE, AZUL]), legend=alt.Legend(title=None, orient="bottom")),
            strokeDash=alt.StrokeDash("serie:N", scale=alt.Scale(domain=["Proyección", "Meta 75"], range=[[0,0],[4,3]]), legend=None),
            tooltip=["semana:O", "serie:N", "puntaje:Q"],
        ).properties(height=300, title="Proyección de mejora")
    )


def _pantalla_login(gestor: GestorUsuarios) -> None:
    _hero()
    col1, col2 = st.columns([1.1, 0.9], gap="large")
    with col1:
        t1, t2 = st.tabs(["Iniciar sesión", "Crear cuenta"])
        with t1:
            with st.form("login"):
                usuario = st.text_input("Usuario", placeholder="admin, estudiante o docente")
                clave = st.text_input("Contraseña", type="password")
                entrar = st.form_submit_button("Ingresar al Panel", type="primary", width="stretch")
            if entrar:
                sesion = gestor.autenticar(usuario, clave)
                if sesion:
                    st.session_state["usuario_sesion"] = sesion
                    st.rerun()
                st.error("Usuario o contraseña incorrectos.")
        with t2:
            with st.form("registro"):
                u = st.text_input("Nuevo usuario")
                n = st.text_input("Nombre completo")
                c = st.text_input("Contraseña (mín. 6)", type="password")
                crear = st.form_submit_button("Registrarme", width="stretch")
            if crear:
                ok, mensaje = gestor.registrar(u, n, "", c)
                st.success(mensaje) if ok else st.warning(mensaje)
    with col2:
        st.subheader("Acceso rápido")
        cuentas = gestor.obtener_cuentas_demo()
        iconos = {"Administrador": ("🛡️", AZUL), "Estudiante": ("🎓", VERDE), "Evaluador": ("📝", AMARILLO)}
        for cuenta in cuentas:
            emoji, color = iconos.get(cuenta["rol"], ("👤", AZUL))
            st.html(
                f'<div class="demo-card" style="--c:{color}"><div class="demo-icon">{emoji}</div>'
                f'<div class="demo-info"><strong>{cuenta["rol"]}</strong>'
                f'<span>@{cuenta["usuario"]} · {cuenta["contrasena"]}</span></div></div>'
            )
        a, b = st.columns(2)
        with a:
            if st.button("Entrar como Admin", width="stretch"):
                st.session_state["usuario_sesion"] = gestor.autenticar("admin", "Salud2026!")
                st.rerun()
        with b:
            if st.button("Entrar como Estudiante", width="stretch"):
                st.session_state["usuario_sesion"] = gestor.autenticar("estudiante", "Habitos2026!")
                st.rerun()


def _reproductor_voz(texto: str) -> None:
    seguro = json.dumps(texto, ensure_ascii=False)
    componente_html(
        f"""
        <div style="font-family:'Segoe UI';background:linear-gradient(120deg,#0F172A,#1D4ED8);color:#fff;
                    padding:14px 16px;border-radius:14px;">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <strong>🔊 Voz inteligente</strong>
            <button id="hablar" style="background:#fff;color:#1D4ED8;border:0;border-radius:8px;padding:7px 12px;font-weight:700;cursor:pointer;">
              Reproducir explicación</button>
          </div>
          <p style="font-size:12px;color:#DBEAFE;line-height:1.5;">{escape(texto)}</p>
        </div>
        <script>
          const t={seguro};
          document.getElementById('hablar').addEventListener('click',()=>{{
            if(!('speechSynthesis' in window)){{alert('Navegador sin síntesis de voz');return;}}
            speechSynthesis.cancel();
            const u=new SpeechSynthesisUtterance(t); u.lang='es-ES'; u.rate=1.02;
            const v=speechSynthesis.getVoices().find(x=>x.lang.toLowerCase().startsWith('es'));
            if(v)u.voice=v; speechSynthesis.speak(u);
          }});
        </script>
        """, height=170,
    )


def _asistente(ctx: dict) -> None:
    _seccion("Asistente con voz inteligente", "Pregunta sobre el panel: el asistente ve los datos y los explica por escrito y en voz alta.")
    if "chat_salud" not in st.session_state:
        st.session_state["chat_salud"] = [{"rol": "asistente", "texto": resumen_plataforma(ctx)}]
    for mensaje in st.session_state["chat_salud"][-8:]:
        clase = "usuario" if mensaje["rol"] == "usuario" else "asistente"
        quien = "Tú" if clase == "usuario" else "Asistente"
        st.html(f'<div class="chat-bubble {clase}"><strong>{quien}:</strong> {escape(mensaje["texto"])}</div>')
    pregunta = st.text_input("Pregunta al asistente", key="pregunta_asistente", placeholder="Ej. ¿Cuál es el riesgo del grupo?")
    if st.button("Enviar pregunta", type="primary", width="stretch") and pregunta.strip():
        st.session_state["chat_salud"].extend([
            {"rol": "usuario", "texto": pregunta.strip()},
            {"rol": "asistente", "texto": responder(pregunta, ctx)},
        ])
        st.rerun()
    columnas = st.columns(4)
    for indice, texto in enumerate(sugerencias()):
        with columnas[indice % 4]:
            if st.button(texto, width="stretch"):
                st.session_state["chat_salud"].extend([
                    {"rol": "usuario", "texto": texto},
                    {"rol": "asistente", "texto": responder(texto, ctx)},
                ])
                st.rerun()
    _reproductor_voz(st.session_state["chat_salud"][-1]["texto"])


def _explicacion_codigo() -> None:
    _seccion("¿Qué significa? y explicación del código", "Glosario, paradigmas y rúbrica del profesor explicados dentro de la plataforma.")
    glosario = {
        "Puntaje de hábitos": "Promedio ponderado del cumplimiento de 7 hábitos (0–100).",
        "Estado de salud": "CRÍTICO <40, EN RIESGO <60, ESTABLE <75, SALUDABLE ≥75.",
        "Riesgo": "Índice inverso al puntaje: combina sueño, actividad, agua, estrés y sustancias.",
        "Anomalía IQR": "Valor atípico frente a Q3 + 1.5×IQR de la cohorte.",
        "IMC": "peso / altura²; normal entre 18.5 y 25.",
    }
    for termino, definicion in glosario.items():
        st.html(f'<div class="insight" style="--accent:{AZUL}"><strong>{termino}:</strong> {definicion}</div>')

    st.subheader("Paradigmas aplicados")
    paradigm = pd.DataFrame([
        {"Paradigma": "POO", "Módulo": "src/modelos/persona.py", "Conceptos": "dataclasses, propiedades, portafolio"},
        {"Paradigma": "Funcional", "Módulo": "src/paradigmas/funcional.py", "Conceptos": "lambda, map, filter, reduce, sorted"},
        {"Paradigma": "Lógico", "Módulo": "src/paradigmas/logico.py", "Conceptos": "hechos, reglas R01–R09, inferencia"},
        {"Paradigma": "Estructuras", "Módulo": "src/paradigmas/pedidos.py", "Conceptos": "Producto, Pedido, Cliente y 4 funciones"},
    ])
    st.dataframe(paradigm, width="stretch", hide_index=True)

    st.subheader("Funciones de la rúbrica de pedidos")
    codigo = """def calcularTotalPagado(pedidos):
    return reduce(lambda total, pedido: total + reduce(
        lambda sub, producto: sub + producto.precio * producto.cantidad,
        pedido.productos, 0.0), pedidos, 0.0)

def firmarProducto(productos, nombre):
    return list(filter(lambda p: p.nombre.lower() == nombre.lower(), productos))

def aplicarDescuento(pedido, porcentaje=0.10):
    return replace(pedido, productos=tuple(
        replace(p, precio=p.precio * (1 - porcentaje)) if p.cantidad > 2 else p
        for p in pedido.productos))

def obtenerNombresCliente(pedidos):
    return list(map(lambda pedido: pedido.cliente.nombre, pedidos))"""
    st.html(f'<div class="codigo-card">{escape(codigo)}</div>')
    st.caption("Explicación completa: docs/GUIA_CODIGO.md y docs/RUBRICA_CUMPLIMIENTO.md")


def _panel(usuario: UsuarioSesion) -> None:
    if "df" not in st.session_state:
        _cargar(RUTA_DATASET)
    df = st.session_state["df"]
    portafolio = st.session_state["portafolio"]
    motor = st.session_state["motor"]
    informe = st.session_state["informe"]

    with st.sidebar:
        st.html('<div class="brand"><div class="brand-mark">S</div><div><strong>Salud & Hábitos</strong><small>Plataforma Inteligente</small></div></div>')
        st.html(f'<div class="user-card"><strong>{usuario.nombre_completo}</strong><span>@{usuario.usuario} · {usuario.rol}</span></div>')
        if st.button("Cerrar sesión", width="stretch"):
            st.session_state.pop("usuario_sesion", None)
            st.rerun()
        st.divider()
        archivo = st.file_uploader("Subir CSV propio", type=["csv"])
        if archivo is not None and st.button("Analizar CSV", width="stretch"):
            ruta_tmp = Path(tempfile.gettempdir()) / f"salud_{archivo.name}"
            ruta_tmp.write_bytes(archivo.getvalue())
            _cargar(ruta_tmp)
            st.rerun()
        if st.button("Regenerar dataset", width="stretch"):
            _cargar(RUTA_DATASET, regenerar=True)
            st.rerun()
        st.divider()
        ocupaciones = sorted(df["ocupacion"].unique().tolist()) if not df.empty else []
        estados = sorted(df["estado_habitos"].unique().tolist()) if not df.empty else []
        ocup_sel = st.multiselect("Ocupación", ocupaciones, default=ocupaciones)
        estado_sel = st.multiselect("Estado de salud", estados, default=estados)
        solo_riesgo = st.checkbox("Solo en riesgo", value=False)

    df_filtrado = filtrar_dataframe(df)
    if ocup_sel:
        df_filtrado = df_filtrado[df_filtrado["ocupacion"].isin(ocup_sel)]
    if estado_sel:
        df_filtrado = df_filtrado[df_filtrado["estado_habitos"].isin(estado_sel)]
    if solo_riesgo:
        df_filtrado = df_filtrado[df_filtrado["en_riesgo"]]
    ids = set(df_filtrado["id_persona"]) if not df_filtrado.empty else set()

    subtitulo = (
        f'<div style="margin-top:.5rem;font-size:.78rem;color:{SLATE};">Sesión: <strong>{usuario.nombre_completo}</strong> · '
        f'{st.session_state["reporte"].registros_validos} registros</div>'
    )
    _hero(subtitulo)

    metricas = calcular_metricas_salud(df_filtrado)
    resumen = calcular_resumen_reduce(portafolio.personas)
    columnas = st.columns(5)
    datos_kpi = [
        ("Personas", str(metricas["n"]), "Registros filtrados", AZUL),
        ("Sueño", f"{metricas['sueno_media']:.1f} h", "Promedio diario", CIAN),
        ("Actividad", f"{metricas['actividad_media']:.0f} min", "Promedio diario", VERDE),
        ("Puntaje", f"{metricas['puntaje_media']:.1f}/100", "Hábitos saludables", AMARILLO),
        ("Riesgo", f"{informe.riesgo_promedio:.1f}/100", "Índice inteligente", ROJO),
    ]
    for columna, (label, valor, nota, color) in zip(columnas, datos_kpi):
        with columna:
            st.html(_kpi(label, valor, nota, color, color))

    t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs([
        "Resumen", "Datos y filtros", "Diagnósticos lógicos", "Analítica inteligente",
        "Evaluador personal", "Simulador y gráficos", "¿Qué significa?", "Asistente de voz",
    ])

    with t1:
        _seccion("Indicadores generales", "Panorama de la cohorte seleccionada")
        st.html(f'<div class="insight" style="--accent:{AZUL}"><strong>Puntaje promedio (reduce):</strong> {resumen["puntaje_promedio"]:.2f} · <strong>Casos en riesgo:</strong> {resumen["casos_riesgo"]} · <strong>Correlación sueño-puntaje:</strong> {metricas["correlacion_sueno_puntaje"]:.3f}</div>')
        a, b = st.columns(2)
        with a:
            st.altair_chart(_grafico_donut(df_filtrado), width="stretch")
        with b:
            st.altair_chart(_grafico_riesgo(informe), width="stretch")
        c, d = st.columns(2)
        tabla = tabla_cumplimiento_habitos(df_filtrado)
        with c:
            st.altair_chart(_grafico_habitos(tabla), width="stretch")
        with d:
            st.altair_chart(_grafico_dispersion(df_filtrado), width="stretch")
        for indice, conclusion in enumerate(informe.conclusiones()):
            st.html(f'<div class="insight" style="--accent:{[AZUL,CIAN,VERDE,AMARILLO][indice%4]}">{conclusion}</div>')

    with t2:
        st.dataframe(df_filtrado, width="stretch", height=400)
        st.download_button("Descargar filtro (CSV)", df_filtrado.to_csv(index=False).encode("utf-8"), "habitos_filtro.csv", "text/csv")
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(resumen_por_ocupacion(df_filtrado), width="stretch", hide_index=True)
        with col2:
            st.dataframe(resumen_por_sexo(df_filtrado), width="stretch", hide_index=True)

    with t3:
        ids_personas = sorted(int(i) for i in df["id_persona"].unique()) if not df.empty else []
        if ids_personas:
            id_sel = st.selectbox("ID de persona", ids_personas)
            persona = portafolio.buscar_por_id(id_sel)
            if persona:
                diag = motor.diagnosticar(persona)
                st.html(f'<div class="insight" style="--accent:{COLORES_ESTADO.get(diag.estado_salud, SLATE)}">{_pill(diag.estado_salud, COLORES_ESTADO.get(diag.estado_salud, SLATE), "#E2E8F01A")} <strong>{persona.nombre}</strong></div>')
                st.code(formatear_diagnostico(persona, diag), language="text")
                for rec in diag.recomendaciones:
                    with st.expander(f"{rec.codigo} · {rec.regla}"):
                        st.write(rec.mensaje)
                        st.metric("Impacto estimado", f"+{rec.impacto_puntos:.1f} pts")

    with t4:
        perfiles = [p for p in sorted(informe.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True) if p.id_persona in ids]
        if perfiles:
            perfil = st.selectbox("Persona por riesgo", perfiles, format_func=lambda p: p.resumen())
            st.html(_gauge(perfil.puntaje_riesgo, perfil.nivel_riesgo))
            x, y, z = st.columns(3)
            x.metric("Riesgo", f"{perfil.puntaje_riesgo:.1f}/100")
            y.metric("Meta", f"{perfil.meta_puntaje:.0f} pts")
            z.metric("Semanas", perfil.semanas_objetivo)
            st.write("Factores:", perfil.factores)
            for accion in perfil.plan_accion:
                color = {"BAJO": VERDE, "MEDIO": AMARILLO, "ALTO": ROJO}[accion.esfuerzo]
                st.html(
                    f'<div class="accion"><div class="accion-head"><span class="accion-titulo">{accion.orden}. {accion.titulo}</span>'
                    f'<span class="accion-impacto">+{accion.impacto_puntos:.1f} pts {_pill(accion.esfuerzo, color, color+"1A")}</span></div>'
                    f'<div class="accion-desc">{accion.descripcion}</div></div>'
                )
        else:
            st.info("Sin perfiles para los filtros actuales.")

    with t5:
        with st.form("evaluador_personal"):
            nombre = st.text_input("Nombre", "Mi perfil")
            sueno = st.number_input("Horas de sueño", 0.0, 24.0, 6.0, 0.5)
            actividad = st.number_input("Minutos de actividad", 0.0, 600.0, 25.0, 5.0)
            agua = st.number_input("Litros de agua", 0.0, 10.0, 1.5, 0.1)
            estres = st.number_input("Estrés (1-5)", 1.0, 5.0, 3.0, 1.0)
            evaluar = st.form_submit_button("Evaluar mis hábitos", type="primary", width="stretch")
        if evaluar:
            persona = Persona(999, nombre, 25, "No especificado", "Estudiante", 1.7, 70.0,
                              RegistroDiario(horas_sueno=sueno, minutos_actividad=actividad, litros_agua=agua, nivel_estres=estres))
            diag = motor.diagnosticar(persona)
            perfil = evaluar_persona(persona, df)
            st.html(_gauge(perfil.puntaje_riesgo, perfil.nivel_riesgo))
            st.code(formatear_diagnostico(persona, diag), language="text")

    with t6:
        puntos = st.number_input("Puntaje actual", 0.0, 100.0, 50.0, 1.0)
        semanas = st.slider("Semanas", 1, 24, 12)
        proy = proyectar_mejora(puntos, semanas, 2.5)
        st.altair_chart(_grafico_proyeccion(proy), width="stretch")
        st.divider()
        st.subheader("Ejemplo de la rúbrica de pedidos")
        pedidos = [Pedido(Cliente("Ana"), (Producto("Pan", 2.0, 3), Producto("Leche", 3.0, 1)))]
        c1, c2, c3 = st.columns(3)
        c1.metric("Total pagado", f"${calcularTotalPagado(pedidos):.2f}")
        c2.metric("Con descuento 10%", f"${aplicarDescuento(pedidos[0], .1).total:.2f}")
        c3.metric("Clientes", ", ".join(obtenerNombresCliente(pedidos)))
        st.divider()
        for ruta in generar_graficos(df, tabla):
            with st.container(border=True):
                st.image(str(ruta), caption=ruta.name, width="stretch")

    with t7:
        _explicacion_codigo()

    with t8:
        _asistente(construir_contexto(df_filtrado, informe, metricas))

    st.html('<div class="footer">Salud & Hábitos · Proyecto final de Lenguaje de Programación</div>')


def main() -> None:
    """Controla login y panel."""
    st.html(ESTILO)
    gestor = GestorUsuarios()
    sesion = st.session_state.get("usuario_sesion")
    if sesion is None:
        _pantalla_login(gestor)
    else:
        _panel(sesion)


if __name__ == "__main__":
    main()
