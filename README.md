# ImpulsaTech – Plataforma Web de Empleabilidad y Marca Profesional

**Trabajo Final de Empleabilidad y Desarrollo Profesional – SENATI**
**Postulación:** Ingeniero de Software con IA · **Empresa objetivo:** TECNO SUR S.A.
**Perfil precargado:** Jared Peter Valerio Lopez

Plataforma web funcional y ligera (FastAPI + SQLite + HTML5/Tailwind/Chart.js) que ejecuta 100 % local en una sola laptop, **sin XAMPP ni servidores pesados**.

---

## 1. Funcionalidades principales

| # | Pestaña | Qué hace |
|---|---------|----------|
| 1 | **Autodiagnóstico Radar y FODA** | 16 preguntas (4 ejes × 4 ítems, escala 1–5) → actualiza **Gráfico Radar en vivo** con Chart.js y permite editar 4 cajas de **Matriz FODA** personal. |
| 2 | **Propósito y Propuesta de Valor** | Formulario de propósito a 3 años, 3 ventajas competitivas, público objetivo y resumen profesional (CV express). |
| 3 | **CV ATS y Checklist LinkedIn/GitHub** | Captura de datos de CV, **vista previa limpia estilo ATS** y botón **Exportar PDF (`window.print()` con `@media print`)** + checklist interactivo con porcentaje de cumplimiento. |
| 4 | **Elevator Pitch 60 s y Simulador STAR** | Editor de guion + **cronómetro interactivo de 60 s** (verde → ámbar → rojo) + 4 preguntas de entrevista con campos **Situación, Tarea, Acción, Resultado**. |
| 5 | **Metas SMART y Plan a 3 Años** | Gestor de metas SMART con **barra de avance** y **timeline editable** Año 1/2/3 con acciones de **Upskilling** y **Reskilling**. |
| 6 | **Recursos por Brecha** | Catálogo filtrable de recursos de upskilling/reskilling recomendados según puntajes < 3.0 del autodiagnóstico. |

### 🔁 Flujo dinámico de recomendaciones
El endpoint `GET /api/recomendaciones` cruza los promedios por eje del autodiagnóstico con el catálogo curado y **resalta como prioritarios** los recursos cuya categoría presente un puntaje **< 3.0** (brecha activa). Si modificas una pregunta en la pestaña 1, las tarjetas de la pestaña 6 se reordenan automáticamente.

---

## 2. Estructura del proyecto

```
impulsatech/
├── main.py              # Backend FastAPI + SQLite (impulsatech.db)
├── requirements.txt     # Dependencias mínimas
├── README.md            # Documentación del proyecto
├── .gitignore           # Exclusiones de entorno local y caché
├── static/
│   ├── index.html       # Estructura semántica y módulos UI
│   ├── styles.css       # Sistema de diseño, tipografía y @media print ATS
│   └── app.js           # Lógica frontend, Chart.js y consumo REST
└── impulsatech.db       # Se crea automáticamente al iniciar (SQLite)
```

---

## 3. Requisitos previos

- **Python 3.10+** (probado con 3.14.7)
- Una terminal estándar (PowerShell, CMD, bash o zsh)
- Puerto `8000` libre en `localhost`

No requiere XAMPP, MySQL, Redis, Docker ni Node.js.

---

## 4. Instalación y ejecución

```bash
# 1) Entrar a la carpeta del proyecto
cd impulsatech

# 2) (Opcional pero recomendado) Crear y activar entorno virtual
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

# 3) Instalar dependencias mínimas
pip install -r requirements.txt

# 4) Levantar el servidor (recarga automática al editar)
uvicorn main:app --reload
```

Al ejecutar `uvicorn`, **se creará automáticamente** la base de datos `impulsatech.db` con las 7 tablas y los registros de ejemplo del perfil de **Jared Peter Valerio Lopez**.

Abrir en el navegador:

```
http://localhost:8000
```

Documentación interactiva Swagger (opcional):

```
http://localhost:8000/docs
```

---

## 5. Endpoints REST disponibles

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/api/health` | Estado del servidor y tablas creadas. |
| `GET` / `POST` / `PUT` | `/api/autodiagnostico` | 16 preguntas radar + resumen por ejes. |
| `GET` / `POST` / `PUT` | `/api/foda` | Matriz FODA personal. |
| `GET` / `POST` / `PUT` | `/api/propuesta-valor` | Propósito + propuesta de valor. |
| `GET` / `POST` / `PUT` | `/api/cv-perfil` | CV ATS + checklist LinkedIn/GitHub. |
| `GET` / `POST` / `PUT` | `/api/pitch-star` | Guion pitch 60 s + 4 preguntas STAR. |
| `GET` / `POST` / `PUT` / `DELETE` | `/api/metas-smart` | Lista / crea / actualiza / elimina metas SMART. |
| `GET` / `POST` / `PUT` | `/api/plan-carrera` | Plan a 3 años (Año 1 / Año 2 / Año 3). |
| `GET` | `/api/recomendaciones` | Motor de brechas + catálogo priorizado (`< 3.0`). |
| `POST` | `/api/reset-demo` | Restaura los datos precargados del perfil. |
| `GET` | `/` | Sirve `static/index.html`. |

---

## 6. Validación rápida (smoke test)

```bash
# En otra terminal, con el servidor corriendo:
curl http://localhost:8000/api/health
curl http://localhost:8000/api/autodiagnostico | python -m json.tool | head
curl http://localhost:8000/api/recomendaciones | python -m json.tool | head
```

Todos deben responder **HTTP 200** y devolver JSON válido.

---

## 7. Persistencia

- **Archivo SQLite único**: `impulsatech.db` (en la misma carpeta del proyecto).
- Las tablas se crean automáticamente al iniciar y se siembran con datos de Jared solo si están vacías.
- Para limpiar y volver a la data de ejemplo: pulsar el botón **"Restaurar demo"** en la interfaz o ejecutar `POST /api/reset-demo`.

---

## 8. Stack técnico

- **Backend:** Python · FastAPI · SQLite · Pydantic v2
- **Frontend:** HTML5 semántico · Tailwind CSS (CDN) · Chart.js (CDN) · JavaScript ES6 vanilla (sin frameworks)
- **Servidor ASGI:** Uvicorn

---

## 9. Notas para la sustentación SENATI

- Toda la UI mantiene la **paleta pizarra oscuro + verde esmeralda `#0F766E`** y es 100 % responsiva.
- El **cronómetro de 60 s** cambia de verde a ámbar a rojo para reforzar la práctica del pitch de elevador.
- El **gráfico radar** se actualiza en tiempo real al mover los *sliders* de las preguntas.
- La **vista previa del CV ATS** aplica estilos `@media print` para que `Ctrl + P` exporte un PDF limpio y legible.
- El **endpoint de recomendaciones** demuestra la lógica de detección de brechas y priorización automática de rutas formativas.

---

© 2026 – Jared Peter Valerio Lopez · SENATI – Trabajo Final de Empleabilidad y Desarrollo Profesional
