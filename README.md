# Salud & Hábitos — Plataforma Inteligente

Proyecto final de **Lenguaje de Programación**: plataforma profesional en Python que analiza hábitos de salud, detecta riesgos y genera planes de mejora. Integra **POO**, **paradigma funcional**, **paradigma lógico**, **estructuras de datos**, **Pandas**, **NumPy**, **Matplotlib**, **Streamlit** y **Tkinter**, con **login**, **asistente con voz** y **19 pruebas automatizadas**.

---

## Estructura en Visual Studio Code

```text
.
├── .streamlit/config.toml        # Tema web
├── .vscode/                      # Run/Debug con F5
├── data/
│   ├── habitos_salud.csv         # Dataset generado (120 registros)
│   ├── usuarios.json             # Usuarios con hash PBKDF2
│   └── README_DATASET.md
├── docs/
│   ├── ANALISIS_Y_DISENO.md      # Rúbricas 1 y 2: requisitos, borde, paradigmas
│   ├── GUIA_CODIGO.md            # Explicación de código
│   ├── RUBRICA_CUMPLIMIENTO.md   # Mapa de las tres imágenes de la rúbrica
│   ├── INFORME_FINAL.md          # Rúbrica 6
│   └── GUIA_PARA_AMIGOS.md       # Comandos y credenciales
├── output/                       # Gráficos y reportes
├── src/
│   ├── modelos/persona.py        # POO
│   ├── datos/cargador.py         # Carga y saneamiento
│   ├── paradigmas/
│   │   ├── funcional.py          # lambda, map, filter, reduce, sorted
│   │   ├── logico.py             # Hechos y reglas R01–R09
│   │   └── pedidos.py            # 4 funciones de la rúbrica
│   ├── analisis/                 # Pandas, NumPy, recomendador, asistente
│   ├── auth/gestor_usuarios.py   # Login y registro
│   ├── visualizacion/            # Gráficos y reportes
│   └── utils/logging_config.py
├── tests/                        # 19 pruebas
├── main.py                       # Consola
├── app_streamlit.py              # Web con login y asistente
├── app_tkinter.py                # Escritorio
├── start.bat                     # Un solo comando para arrancar
└── requirements.txt
```

---

## Ejecutar

```powershell
# Forma fácil
.\start.bat

# O paso a paso
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
```

- Web: `http://localhost:8501`
- Misma Wi‑Fi: `http://192.168.1.3:8501`
- Consola: `.\.venv\Scripts\python.exe main.py --auto`
- Escritorio: `.\.venv\Scripts\python.exe app_tkinter.py`
- Pruebas: `.\.venv\Scripts\python.exe -m pytest -v tests`

### Login
| Usuario | Contraseña |
|---|---|
| `admin` | `Salud2026!` |
| `estudiante` | `Habitos2026!` |
| `docente` | `Evaluacion2026!` |

---

## Conceptos aplicados

- **POO**: `Persona` con `__post_init__`, propiedades `imc` y `puntaje_habitos`, `PortafolioPersonas`.
- **Funcional**: predicados `lambda`, `filter`, `map`, `reduce`, `sorted`, `componer`.
- **Lógico**: `HechosSalud`, `ReglaLogica` y motor de inferencia con reglas R01–R09.
- **Estructuras de datos**: `dataclasses` inmutables y las cuatro funciones de pedidos de la rúbrica.
- **Datos**: limpieza de CSV, `apply(lambda ...)`, `groupby`, percentiles, correlación y proyecciones.
- **Interfaz**: 8 pestañas, gráficos Altair, asistente con voz y tema corporativo.

La documentación completa para defender el proyecto está en `docs/`.
