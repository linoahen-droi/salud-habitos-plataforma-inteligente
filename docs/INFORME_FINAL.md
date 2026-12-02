# Informe Final — Salud & Hábitos

**Proyecto final de Lenguaje de Programación** · Python · POO · Funcional · Lógico · Pandas · NumPy · Matplotlib · Streamlit · Tkinter

---

## 1. Resumen ejecutivo

Se construyó una plataforma inteligente para analizar los hábitos de salud de 120 personas: sueño, alimentación, actividad física, hidratación, descanso, estrés y tiempo de pantalla. El sistema sanea los datos, calcula un puntaje de hábitos, aplica reglas lógicas R01–R09, detecta anomalías y propone planes de acción personalizados. La solución se entrega en tres frentes: consola, plataforma web con login y asistente con voz, y aplicación de escritorio.

## 2. Problema y solución

El problema central es que los hábitos se registran pero no se analizan: una persona puede saber que durmió poco sin entender el impacto acumulado ni qué cambio generaría mayor mejora. La plataforma convierte cada hábito en un porcentaje de cumplimiento frente a una meta, lo pondera, detecta desviaciones atípicas y genera recomendaciones ordenadas por impacto y esfuerzo.

## 3. Arquitectura

| Capa | Archivos | Responsabilidad |
|---|---|---|
| Dominio | `src/modelos/persona.py` | `Persona`, `RegistroDiario`, `PortafolioPersonas`, `DiagnosticoSalud`, `Recomendacion` |
| Datos | `src/datos/cargador.py` | Generación y saneamiento del CSV, `ReporteCarga` |
| Paradigmas | `src/paradigmas/` | Funcional, lógico y estructuras de datos (pedidos) |
| Analítica | `src/analisis/` | Pandas, NumPy, recomendador y asistente |
| Presentación | `main.py`, `app_streamlit.py`, `app_tkinter.py`, `src/visualizacion/` | Consola, web, escritorio y reportes |
| Soporte | `src/auth/`, `src/utils/`, `tests/` | Login PBKDF2, logging y 19 pruebas |

## 4. Resultados

- 120 registros sintéticos reproducibles (semilla 42) con casos de borde incluidos.
- 7 hábitos evaluados con metas y ponderaciones.
- 9 reglas lógicas y un puntaje de hábitos 0–100.
- Riesgo 0–100 y detección de anomalías por IQR.
- 4 gráficos PNG y 4 reportes exportables.
- 8 pestañas en el panel web, incluyendo evaluador personal y asistente con voz.
- 19 pruebas automatizadas en verde.

## 5. Aportes por paradigma

- **POO**: entidades con invariantes y propiedades calculadas (`imc`, `puntaje_habitos`).
- **Funcional**: `lambda`, `map`, `filter`, `reduce`, `sorted` y composición sin mutar entradas.
- **Lógico**: hechos inmutables y reglas declarativas auditables.
- **Estructuras de datos**: `dataclasses` inmutables para `Producto`, `Pedido` y `Cliente`, con las cuatro funciones de la rúbrica.

## 6. Conclusiones

El proyecto cumple la rúbrica del profesor en sus seis criterios y además incluye la rúbrica específica de pedidos como un módulo independiente y probado. La separación por capas permite cambiar la interfaz sin reescribir la lógica, y las pruebas garantizan que los cálculos sigan siendo correctos ante cambios futuros.

---

## Anexo — Ejecución

```powershell
.\start.bat
# o
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
.\.venv\Scripts\python.exe main.py --auto
.\.venv\Scripts\python.exe -m pytest -v tests
```

Cuentas demo: `admin / Salud2026!`, `estudiante / Habitos2026!`, `docente / Evaluacion2026!`.
