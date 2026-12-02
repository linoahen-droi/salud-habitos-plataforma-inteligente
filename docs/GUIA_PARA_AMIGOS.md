# Guía para amigos y docente — Salud & Hábitos

## 1. Explicación corta
**Salud & Hábitos** es una plataforma en Python que analiza los hábitos diarios de 120 personas: sueño, comidas saludables, actividad física, agua, descanso, estrés y pantallas. Calcula un puntaje de 0 a 100, detecta cuáles hábitos fallan y propone un plan de mejora. Tiene login, panel web interactivo y un asistente que habla.

## 2. Credenciales
| Usuario | Contraseña | Rol |
|---|---|---|
| `admin` | `Salud2026!` | Administrador |
| `estudiante` | `Habitos2026!` | Estudiante |
| `docente` | `Evaluacion2026!` | Evaluador |

También hay botones de acceso rápido en la pantalla de login.

## 3. Comandos para levantar el proyecto (PowerShell)
```powershell
cd "C:\Users\USUARIO\Documents\plafatoma  inteligente de  python final salud y habitos"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
```
O simplemente: **doble clic en `start.bat`**.

Abre `http://localhost:8501`. Para amigos en la misma Wi‑Fi: `http://192.168.1.3:8501`.

## 4. Otros modos
```powershell
.\.venv\Scripts\python.exe main.py --auto        # consola, genera gráficos y reportes
.\.venv\Scripts\python.exe main.py               # menú interactivo
.\.venv\Scripts\python.exe app_tkinter.py        # escritorio
.\.venv\Scripts\python.exe -m pytest -v tests    # 19 pruebas
```

## 5. Qué ver en el panel
1. **Resumen**: KPIs, donut de salud, cumplimiento por hábito y conclusiones.
2. **Datos y filtros**: dataset enriquecido y agregaciones por ocupación/sexo.
3. **Diagnósticos lógicos**: reglas R01–R09 por persona.
4. **Analítica inteligente**: riesgo, anomalías y plan de acción.
5. **Evaluador personal**: ingresa tus hábitos y recibe diagnóstico.
6. **Simulador y gráficos**: proyección de mejora y ejemplo de pedidos de la rúbrica.
7. **¿Qué significa?**: glosario y explicación del código.
8. **Asistente de voz**: pregunta y escucha la respuesta.

## 6. Link público
Para un enlace permanente: `share.streamlit.io` → iniciar sesión con GitHub → seleccionar el repo → rama `main` → `app_streamlit.py` → **Deploy**.
