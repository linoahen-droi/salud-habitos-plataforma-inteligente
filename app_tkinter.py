r"""Aplicación de escritorio (Tkinter) de Salud & Hábitos."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import ttk

from main import RUTA_DATASET
from src.analisis.estadisticas_np import calcular_metricas_salud, proyectar_mejora
from src.analisis.procesador_pd import enriquecer_dataframe, resumen_por_ocupacion, tabla_cumplimiento_habitos
from src.datos.cargador import cargar_csv_salud, generar_dataset_ejemplo
from src.paradigmas.funcional import calcular_resumen_reduce
from src.utils.logging_config import configurar_logging


class AplicacionTk:
    """Ventana principal con pestañas resumen, tablas y simulador."""

    def __init__(self, root: tk.Tk, ruta: Path = RUTA_DATASET) -> None:
        self.root = root
        self.root.title("Salud & Hábitos · Plataforma Inteligente")
        self.root.geometry("1150x760")
        self._estilo()
        self._ui()
        self.cargar(ruta)

    def _estilo(self) -> None:
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(".", background="#F8FAFC", font=("Segoe UI", 10))
        estilo.configure("TButton", background="#1D4ED8", foreground="white", padding=(10, 6))
        estilo.configure("Header.TFrame", background="#0F172A")
        estilo.configure("Header.TLabel", background="#0F172A", foreground="white", font=("Segoe UI", 16, "bold"))
        estilo.configure("Treeview.Heading", background="#EEF2FF", foreground="#1E3A8A")

    def _ui(self) -> None:
        marco = ttk.Frame(self.root, padding=10)
        marco.pack(fill=tk.BOTH, expand=True)
        cabecera = ttk.Frame(marco, style="Header.TFrame", padding=(16, 12))
        cabecera.pack(fill=tk.X)
        ttk.Label(cabecera, text="🌱 Salud & Hábitos · Plataforma Inteligente", style="Header.TLabel").pack(anchor=tk.W)

        self.notebook = ttk.Notebook(marco)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        self.resumen = ttk.Frame(self.notebook, padding=10)
        self.tablas = ttk.Frame(self.notebook, padding=10)
        self.simulador = ttk.Frame(self.notebook, padding=10)
        for pest, texto in ((self.resumen, " Resumen "), (self.tablas, " Tablas "), (self.simulador, " Simulador ")):
            self.notebook.add(pest, text=texto)

        self.texto_resumen = tk.Text(self.resumen, wrap=tk.WORD, font=("Consolas", 10))
        self.texto_resumen.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(self.tablas, show="headings", height=18)
        self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        barra = ttk.Scrollbar(self.tablas, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=barra.set)
        barra.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Label(self.simulador, text="Puntaje actual").pack(anchor=tk.W)
        self.entrada_puntaje = ttk.Entry(self.simulador, width=12)
        self.entrada_puntaje.insert(0, "50")
        self.entrada_puntaje.pack(anchor=tk.W)
        ttk.Button(self.simulador, text="Simular", command=self.simular).pack(anchor=tk.W, pady=6)
        self.texto_simulacion = tk.Text(self.simulador, height=14, wrap=tk.WORD, font=("Consolas", 10))
        self.texto_simulacion.pack(fill=tk.BOTH, expand=True)

    def cargar(self, ruta: Path) -> None:
        """Carga el dataset y actualiza las vistas."""
        ruta = Path(ruta)
        if not ruta.exists():
            generar_dataset_ejemplo(ruta, 120, 42)
        df_raw, portafolio, reporte = cargar_csv_salud(ruta)
        self.df = enriquecer_dataframe(df_raw)
        self.portafolio = portafolio
        metricas = calcular_metricas_salud(self.df)
        resumen = calcular_resumen_reduce(portafolio.personas)
        self.texto_resumen.delete("1.0", tk.END)
        self.texto_resumen.insert(tk.END, (
            f"Registros: {reporte.registros_validos}\n"
            f"Sueño promedio: {metricas['sueno_media']:.2f} h\n"
            f"Puntaje promedio: {metricas['puntaje_media']:.2f}/100\n"
            f"Riesgo: {metricas['pct_riesgo']:.1f}%\n"
            f"Puntaje total (reduce): {resumen['puntaje_total']:.2f}\n"
        ))
        self.actualizar_tabla()

    def actualizar_tabla(self) -> None:
        """Muestra el dataset enriquecido en el Treeview."""
        columnas = [str(c) for c in self.df.columns[:12]]
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = columnas
        for col in columnas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        for fila in self.df[columnas].head(200).itertuples(index=False, name=None):
            self.tree.insert("", tk.END, values=[f"{v:.2f}" if isinstance(v, float) else str(v) for v in fila])

    def simular(self) -> None:
        """Proyecta la mejora de hábitos a 12 semanas."""
        try:
            puntaje = float(self.entrada_puntaje.get())
        except ValueError:
            self.texto_simulacion.insert(tk.END, "Ingrese un puntaje válido.\n")
            return
        proy = proyectar_mejora(puntaje, 12, 2.5)
        self.texto_simulacion.delete("1.0", tk.END)
        for semana, valor in zip(proy["semanas"], proy["proyectado"]):
            self.texto_simulacion.insert(tk.END, f"Semana {semana:2d}: {valor:.1f} pts\n")


def main() -> None:
    configurar_logging()
    root = tk.Tk()
    AplicacionTk(root)
    root.mainloop()


if __name__ == "__main__":
    main()
