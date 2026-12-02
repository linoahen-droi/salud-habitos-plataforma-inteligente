"""Pruebas de autenticación, asistente con voz e interfaces."""

from pathlib import Path

import pytest

from src.analisis.asistente import construir_contexto, responder, resumen_plataforma, sugerencias
from src.analisis.estadisticas_np import calcular_metricas_salud
from src.analisis.procesador_pd import enriquecer_dataframe
from src.analisis.recomendador import evaluar_cohorte
from src.auth.gestor_usuarios import GestorUsuarios
from src.datos.cargador import cargar_csv_salud, generar_dataset_ejemplo


RAIZ = Path(__file__).resolve().parents[1]


def test_login_y_registro(tmp_path: Path) -> None:
    gestor = GestorUsuarios(tmp_path / "usuarios.json")
    sesion = gestor.autenticar("admin", "Salud2026!")
    assert sesion is not None and sesion.rol == "Administrador"
    assert gestor.autenticar("admin", "mala") is None
    ok, _ = gestor.registrar("ana", "Ana Pérez", "", "Segura123")
    assert ok
    assert gestor.autenticar("ANA", "Segura123").nombre_completo == "Ana Pérez"
    assert not gestor.registrar("ana", "Otra", "", "Segura123")[0]


def _contexto(tmp_path: Path) -> dict:
    ruta = tmp_path / "d.csv"
    generar_dataset_ejemplo(ruta, 15, 5)
    df_raw, portafolio, _ = cargar_csv_salud(ruta)
    df = enriquecer_dataframe(df_raw)
    informe = evaluar_cohorte(portafolio.personas, df)
    return construir_contexto(df, informe, calcular_metricas_salud(df))


def test_asistente(tmp_path: Path) -> None:
    ctx = _contexto(tmp_path)
    assert ctx["personas"] == 15
    assert "Salud" in resumen_plataforma(ctx)
    assert "riesgo" in responder("¿Cuál es el riesgo?", ctx).lower()
    assert "sueño" in responder("¿Cuánto duermen?", ctx).lower()
    assert "código" in responder("¿Cómo explico el código?", ctx).lower()
    assert "localhost:8501" in responder("¿Cómo arranco?", ctx)
    assert len(sugerencias()) >= 5


def test_app_streamlit_con_login(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(RAIZ)
    app = AppTest.from_file(str(RAIZ / "app_streamlit.py"), default_timeout=120)
    app.run()
    assert not app.exception, [str(e.value) for e in app.exception]
    assert len(app.tabs) == 2  # login / registro
    boton = next(b for b in app.button if "Admin" in b.label)
    boton.click()
    app.run()
    assert not app.exception, [str(e.value) for e in app.exception]
    assert len(app.tabs) == 8
    assert len(app.dataframe) >= 3


def test_app_tkinter(monkeypatch: pytest.MonkeyPatch) -> None:
    tkinter = pytest.importorskip("tkinter")
    monkeypatch.chdir(RAIZ)
    try:
        root = tkinter.Tk()
    except tkinter.TclError as exc:
        pytest.skip(f"Sin display: {exc}")
    try:
        root.withdraw()
        from app_tkinter import AplicacionTk
        app = AplicacionTk(root)
        assert app.portafolio.total() == 120
        app.simular()
        assert "Semana  1" in app.texto_simulacion.get("1.0", tkinter.END)
    finally:
        root.destroy()
