# Análisis de Requisitos, Casos de Borde y Selección de Paradigmas

## 1. Comprensión del problema y análisis de requisitos

### 1.1 Planteamiento
Los hábitos diarios (sueño, alimentación, actividad física, hidratación, descanso, estrés y tiempo de pantalla) determinan la salud de una persona. Sin una herramienta que recoja y analice estos datos, es difícil detectar riesgos, entender qué hábito falla y cuánto se puede mejorar. El proyecto resuelve esto con una plataforma inteligente que sanea datos, calcula indicadores, aplica reglas lógicas y propone planes de acción personalizados.

### 1.2 Requisitos funcionales
- **RF1 — Carga y saneamiento**: leer/generar un CSV de 120 registros con 7 hábitos, corrigiendo nulos, negativos y columnas faltantes y registrando el ajuste en `ReporteCarga`.
- **RF2 — Modelo de dominio**: representar `Persona`, `RegistroDiario`, `PortafolioPersonas`, `DiagnosticoSalud` y `Recomendacion` con invariantes.
- **RF3 — Transformaciones**: calcular IMC, categoría de IMC, cumplimiento por hábito, puntaje 0–100 y estado de salud con Pandas.
- **RF4 — Paradigma funcional**: filtrar, transformar y agregar con `lambda`, `map`, `filter`, `reduce`, `sorted` y composición.
- **RF5 — Paradigma lógico**: base de hechos `HechosSalud` y reglas `R01`–`R09` con motor de encadenamiento hacia adelante.
- **RF6 — Estructuras de datos del curso**: `Producto`, `Pedido`, `Cliente` y las cuatro funciones de la rúbrica (`calcularTotalPagado`, `firmarProducto`, `aplicarDescuento`, `obtenerNombresCliente`).
- **RF7 — Analítica inteligente**: riesgo 0–100, anomalías IQR, metas y plan de acción priorizado por impacto/esfuerzo.
- **RF8 — Interfaces**: consola, Streamlit con login/panel/asistente con voz y Tkinter.
- **RF9 — Pruebas y documentación**: suite pytest y guías académicas.

### 1.3 Casos de borde
1. **Sueño en cero o negativo**: se sanea a 0 y activa la regla `R02` (ausencia de datos).
2. **Estrés 0**: se normaliza a 1 para evitar divisiones y valores fuera de escala.
3. **Columnas faltantes o valores `NaN`/texto**: `pd.to_numeric(errors="coerce")` y relleno seguro.
4. **CSV vacío o inexistente**: excepciones explícitas (`FileNotFoundError`, `ValueError`).
5. **Desviación estándar nula en NumPy**: correlación devuelve `0.0`.
6. **Cohorte vacía en el recomendador**: informe vacío y mensaje descriptivo.
7. **IQR cero**: el detector de anomalías usa media ± 2σ; si σ es 0, no reporta anomalía.
8. **Filtros sin resultados**: las vistas muestran mensajes informativos.
9. **Entorno sin pantalla**: la prueba de Tkinter se omite con `pytest.skip`.

---

## 2. Diseño y selección de paradigmas y lenguaje

Se eligió **Python** por su tipado dinámico con anotaciones, `dataclasses` y librerías de análisis. Se integran los tres paradigmas evaluados en el curso:

| Paradigma | Módulo | Conceptos aplicados | Justificación |
|---|---|---|---|
| **POO / Imperativo** | `src/modelos/persona.py`, `main.py` | Clases, `__post_init__`, `@property`, portafolio, bucles y condicionales | Modela entidades con estado e invariantes; controla el flujo del menú y del panel. |
| **Funcional** | `src/paradigmas/funcional.py` | Funciones puras, `lambda`, `map`, `filter`, `reduce`, `sorted`, `componer` | Permite filtrar y agregar colecciones sin mutar los objetos originales. |
| **Lógico** | `src/paradigmas/logico.py` | `HechosSalud`, `ReglaLogica`, `MotorInferenciaSalud` | Separa el conocimiento (R01–R09) del flujo; auditable y extensible. |
| **Estructuras de datos** | `src/paradigmas/pedidos.py` | `dataclasses` inmutables, tuplas, `replace`, diccionarios | Cumple la rúbrica específica de pedidos con funciones puras. |

Complementan **Pandas** (`procesador_pd.py`), **NumPy** (`estadisticas_np.py`) y **Matplotlib** (`graficos.py`), además de **Streamlit** para la plataforma web y **Tkinter** para el escritorio.

---

## 3. Verificación

La suite `pytest` contiene 19 pruebas que cubren modelos, paradigmas, carga, análisis, recomendador, autenticación, asistente e interfaces:

```powershell
python -m pytest -v tests
```
