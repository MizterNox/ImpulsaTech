from __future__ import annotations

import json
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "impulsatech.db"
STATIC_DIR = BASE_DIR / "static"


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================================================
# MODELOS PYDANTIC
# =====================================================================


class PreguntaAutodiagnostico(BaseModel):
    id: int
    categoria: str
    codigo_categoria: str
    enunciado: str
    puntaje: int = Field(ge=1, le=5)


class AutodiagnosticoPayload(BaseModel):
    preguntas: List[PreguntaAutodiagnostico]


class FodaPayload(BaseModel):
    fortalezas: str
    oportunidades: str
    debilidades: str
    amenazas: str


class PropuestaValorPayload(BaseModel):
    proposito_3_anios: str
    ventaja_1: str
    ventaja_2: str
    ventaja_3: str
    publico_objetivo: str
    resumen_profesional: str


class ChecklistItem(BaseModel):
    id: str
    plataforma: str
    criterio: str
    completado: bool


class CvPerfilPayload(BaseModel):
    nombre_completo: str
    titulo_profesional: str
    email: str
    telefono: str
    ubicacion: str
    linkedin_url: str
    github_url: str
    portafolio_url: str
    perfil_ats: str
    experiencia: str
    proyectos_destacados: str
    educacion: str
    habilidades_tecnicas: str
    certificaciones: str
    idiomas: str
    checklist: List[ChecklistItem]


class PreguntaStar(BaseModel):
    id: int
    competencia: str
    pregunta: str
    situacion: str
    tarea: str
    accion: str
    resultado: str


class PitchStarPayload(BaseModel):
    guion_pitch: str
    empresa_objetivo: str = "TECNO SUR S.A."
    rol_postulado: str = "Ingeniero de Software con IA"
    preguntas_star: List[PreguntaStar]


class MetaSmartItem(BaseModel):
    id: Optional[int] = None
    titulo: str
    especifico: str
    medible: str
    alcanzable: str
    relevante: str
    tiempo: str
    progreso: int = Field(ge=0, le=100, default=0)
    prioridad: str = "Alta"


class MetasSmartBulkPayload(BaseModel):
    metas: List[MetaSmartItem]


class PlanAnioItem(BaseModel):
    anio: int = Field(ge=1, le=3)
    etapa: str
    rol_objetivo: str
    hito_principal: str
    acciones_upskilling: str
    acciones_reskilling: str
    indicador_exito: str
    progreso: int = Field(ge=0, le=100, default=0)


class PlanCarreraPayload(BaseModel):
    etapas: List[PlanAnioItem]


# =====================================================================
# DATOS PRECARGADOS DE EJEMPLO — JARED PETER VALERIO LOPEZ (SENATI)
# =====================================================================

DEFAULT_AUTODIAGNOSTICO: List[Dict[str, Any]] = [
    # Eje 1: Competencias Técnicas (Promedio 4.25)
    {
        "id": 1,
        "categoria": "Competencias Técnicas",
        "codigo_categoria": "tecnicas",
        "enunciado": "Desarrollo de APIs REST escalables con Python (FastAPI) e integración con bases de datos relacionales (SQL/SQLite/PostgreSQL).",
        "puntaje": 5,
    },
    {
        "id": 2,
        "categoria": "Competencias Técnicas",
        "codigo_categoria": "tecnicas",
        "enunciado": "Entrenamiento, ajuste e integración de modelos de Machine Learning e IA Generativa (Scikit-learn, PyTorch, LLMs) en entornos productivos.",
        "puntaje": 4,
    },
    {
        "id": 3,
        "categoria": "Competencias Técnicas",
        "codigo_categoria": "tecnicas",
        "enunciado": "Construcción de interfaces web modernas, responsivas y visualización de datos (HTML5, Tailwind CSS, JavaScript, Chart.js).",
        "puntaje": 4,
    },
    {
        "id": 4,
        "categoria": "Competencias Técnicas",
        "codigo_categoria": "tecnicas",
        "enunciado": "Control de versiones con Git/GitHub, contenerización básica con Docker y buenas prácticas de pruebas automatizadas (CI/CD).",
        "puntaje": 4,
    },
    # Eje 2: Habilidades Blandas (Promedio 3.75)
    {
        "id": 5,
        "categoria": "Habilidades Blandas",
        "codigo_categoria": "blandas",
        "enunciado": "Comunicación asertiva para traducir requerimientos técnicos de IA a lenguaje de negocio ante clientes y líderes de TECNO SUR S.A.",
        "puntaje": 4,
    },
    {
        "id": 6,
        "categoria": "Habilidades Blandas",
        "codigo_categoria": "blandas",
        "enunciado": "Trabajo colaborativo bajo marcos ágiles (Scrum/Kanban), cumplimiento de sprints y retroalimentación constructiva.",
        "puntaje": 4,
    },
    {
        "id": 7,
        "categoria": "Habilidades Blandas",
        "codigo_categoria": "blandas",
        "enunciado": "Pensamiento crítico y resolución estructurada de incidentes bajo presión operativa.",
        "puntaje": 4,
    },
    {
        "id": 8,
        "categoria": "Habilidades Blandas",
        "codigo_categoria": "blandas",
        "enunciado": "Liderazgo de presentaciones ejecutivas, negociación de alcances y gestión de stakeholders.",
        "puntaje": 3,
    },
    # Eje 3: Inglés Técnico (Promedio 2.50 -> Brecha activa < 3.0 para demostración)
    {
        "id": 9,
        "categoria": "Inglés Técnico",
        "codigo_categoria": "ingles",
        "enunciado": "Comprensión lectora de documentación oficial de APIs, papers de IA (arXiv) y repositorios internacionales.",
        "puntaje": 3,
    },
    {
        "id": 10,
        "categoria": "Inglés Técnico",
        "codigo_categoria": "ingles",
        "enunciado": "Expresión oral fluida en Daily Standups, revisiones técnicas y entrevistas laborales en inglés.",
        "puntaje": 2,
    },
    {
        "id": 11,
        "categoria": "Inglés Técnico",
        "codigo_categoria": "ingles",
        "enunciado": "Redacción técnica en inglés de commits, READMEs profesionales, pull requests y documentación de arquitectura.",
        "puntaje": 3,
    },
    {
        "id": 12,
        "categoria": "Inglés Técnico",
        "codigo_categoria": "ingles",
        "enunciado": "Comprensión auditiva de conferencias tecnológicas internacionales, soporte a proveedores cloud y webinars en vivo.",
        "puntaje": 2,
    },
    # Eje 4: Valores (Promedio 4.75)
    {
        "id": 13,
        "categoria": "Valores",
        "codigo_categoria": "valores",
        "enunciado": "Ética profesional en el manejo de datos sensibles, privacidad y mitigación de sesgos en sistemas de Inteligencia Artificial.",
        "puntaje": 5,
    },
    {
        "id": 14,
        "categoria": "Valores",
        "codigo_categoria": "valores",
        "enunciado": "Puntualidad, responsabilidad y compromiso con la calidad entregable en cada iteración de software.",
        "puntaje": 5,
    },
    {
        "id": 15,
        "categoria": "Valores",
        "codigo_categoria": "valores",
        "enunciado": "Aprendizaje continuo y adaptabilidad proactiva frente a nuevas tecnologías emergentes.",
        "puntaje": 5,
    },
    {
        "id": 16,
        "categoria": "Valores",
        "codigo_categoria": "valores",
        "enunciado": "Vocación de servicio, respeto a la diversidad e impacto sostenible en la transformación digital regional.",
        "puntaje": 4,
    },
]

DEFAULT_FODA: Dict[str, str] = {
    "fortalezas": (
        "• Formación sólida en Ingeniería de Software con IA en SENATI con enfoque práctico dual.\n"
        "• Dominio de Python (FastAPI), SQL, automatización de procesos e integración de modelos predictivos y LLMs.\n"
        "• Capacidad para construir prototipos Full-Stack ligeros orientados a resultados de negocio.\n"
        "• Alto sentido ético, responsabilidad y aprendizaje autodidacta acelerado."
    ),
    "oportunidades": (
        "• Expansión de TECNO SUR S.A. en proyectos de transformación digital, analítica predictiva y automatización empresarial en el sur del país.\n"
        "• Alta demanda de desarrolladores capaces de integrar IA Generativa y agentes inteligentes en sistemas ERP/CRM existentes.\n"
        "• Acceso a certificaciones globales Cloud/AI (AWS, Azure, DeepLearning.AI) y comunidades tech remotas."
    ),
    "debilidades": (
        "• Nivel de inglés conversacional (speaking/listening) en etapa intermedia-baja (B1 en progreso), limitando entrevistas internacionales fluidas.\n"
        "• Experiencia aún inicial en despliegues Cloud de alta disponibilidad (Kubernetes / MLOps empresarial a gran escala).\n"
        "• Necesidad de mayor visibilidad de marca personal mediante publicaciones técnicas semanales en LinkedIn."
    ),
    "amenazas": (
        "• Rápida obsolescencia de frameworks de IA si no se mantiene una rutina constante de upskilling.\n"
        "• Alta competencia de perfiles junior/mid en procesos de selección tech con filtros ATS automatizados.\n"
        "• Exigencia creciente de inglés B2/C1 y certificaciones cloud verificables para ascensos a roles Senior."
    ),
}

DEFAULT_PROPUESTA_VALOR: Dict[str, str] = {
    "proposito_3_anios": (
        "Consolidarme en un plazo de 3 años como Arquitecto de Soluciones de Software e Inteligencia Artificial en TECNO SUR S.A., "
        "liderando el diseño y despliegue de productos digitales inteligentes que optimicen procesos críticos, reduzcan costos operativos "
        "y aceleren la competitividad tecnológica de las empresas del sur del Perú con ética y excelencia técnica."
    ),
    "ventaja_1": "Perfil híbrido Full-Stack + IA Aplicada: construyo desde la base de datos y APIs en FastAPI hasta modelos predictivos listos para producción.",
    "ventaja_2": "Enfoque pragmático SENATI orientado al ROI: transformo problemas operativos complejos de negocio en soluciones ligeras, medibles y mantenibles.",
    "ventaja_3": "Cultura de calidad, ética de datos y aprendizaje ágil: adopción rápida de nuevas herramientas de IA Generativa, automatización y buenas prácticas Git.",
    "publico_objetivo": (
        "Gerencia de Tecnología, Líderes de Ingeniería de Software, Jefaturas de Innovación Digital y Reclutadores IT de TECNO SUR S.A., "
        "así como empresas B2B del sector industrial, logístico y servicios empresariales que requieran modernización de software con IA."
    ),
    "resumen_profesional": (
        "Soy Jared Peter Valerio Lopez, especialista en formación avanzada de Ingeniería de Software con Inteligencia Artificial (SENATI). "
        "Ayudo a equipos de ingeniería como TECNO SUR S.A. a desarrollar aplicaciones web escalables, automatizar flujos de datos y desplegar "
        "soluciones de IA aplicada usando Python, FastAPI, SQL y arquitecturas modernas, logrando reducir tiempos operativos y mejorar la toma de decisiones."
    ),
}

DEFAULT_CV_PERFIL: Dict[str, Any] = {
    "nombre_completo": "JARED PETER VALERIO LOPEZ",
    "titulo_profesional": "Ingeniero de Software con Inteligencia Artificial | Python Backend & AI Developer",
    "email": "jared.valerio.ia@correo.pe",
    "telefono": "+51 958 742 310",
    "ubicacion": "Arequipa / Sur del Perú (Disponibilidad Presencial e Híbrida – TECNO SUR S.A.)",
    "linkedin_url": "linkedin.com/in/jared-valerio-lopez-ai",
    "github_url": "github.com/jaredvalerio-ia",
    "portafolio_url": "impulsatech.jaredvalerio.dev",
    "perfil_ats": (
        "Profesional técnico de Ingeniería de Software con Inteligencia Artificial en SENATI con sólida experiencia práctica en desarrollo "
        "Backend con Python (FastAPI), bases de datos SQL, diseño de interfaces web modernas y construcción de modelos de Machine Learning "
        "y visión computacional. Orientado a generar valor medible en TECNO SUR S.A. mediante automatización inteligente de procesos, "
        "código limpio, metodologías ágiles Scrum y ética en el tratamiento de datos."
    ),
    "experiencia": (
        "DESARROLLADOR DE SOFTWARE E IA (PRÁCTICAS PRE-PROFESIONALES / PROYECTOS APLICADOS) | 2025 – Actualidad\n"
        "• Diseñé e implementé APIs RESTful con Python y FastAPI reduciendo en 40% los tiempos de respuesta en consultas operativas locales.\n"
        "• Desarrollé módulos predictivos con Scikit-learn y pipelines de preprocesamiento de datos estructurados en SQLite/PostgreSQL.\n"
        "• Construí paneles ejecutivos interactivos con HTML5, Tailwind CSS y Chart.js para monitoreo de KPIs en tiempo real.\n"
        "• Colaboré bajo metodología Scrum utilizando control de versiones Git/GitHub, revisiones de código y documentación técnica clara."
    ),
    "proyectos_destacados": (
        "• ImpulsaTech (Plataforma de Empleabilidad & Analítica de Talento para TECNO SUR S.A.): Arquitectura ligera en FastAPI + SQLite con diagnóstico radar y motor de recomendaciones.\n"
        "• Motor de Clasificación y Predicción Operativa con ML: Pipeline end-to-end en Python para análisis automatizado de registros empresariales con precisión > 89%.\n"
        "• Sistema de Visión Computacional en Tiempo Real: Detección de patrones mediante OpenCV/MediaPipe optimizado para ejecución local en hardware estándar."
    ),
    "educacion": (
        "SENATI – Servicio Nacional de Adiestramiento en Trabajo Industrial (2023 – 2026)\n"
        "Carrera Profesional: Ingeniería de Software con Inteligencia Artificial (Último ciclo / Formación Dual)"
    ),
    "habilidades_tecnicas": (
        "Python, FastAPI, SQL, SQLite, PostgreSQL, Machine Learning (Scikit-learn, Pandas, NumPy), Visión Computacional (OpenCV), "
        "Integración de LLMs / Prompt Engineering, HTML5, Tailwind CSS, JavaScript ES6+, Chart.js, Git, GitHub, Docker básico, Scrum, Linux."
    ),
    "certificaciones": (
        "• Fundamentos de Inteligencia Artificial y Machine Learning con Python – Especialización Técnica\n"
        "• Desarrollo Backend Moderno con FastAPI y Arquitectura de APIs REST\n"
        "• Metodologías Ágiles Scrum & Gestión de Proyectos de Software\n"
        "• Ciberseguridad y Ética de Datos en Aplicaciones Empresariales"
    ),
    "idiomas": "Español (Nativo) | Inglés Técnico (Lectura técnica B1+, Conversacional en plan activo hacia B2)",
    "checklist": [
        {"id": "li_1", "plataforma": "LinkedIn", "criterio": "Fotografía profesional nítida y banner personalizado alusivo a Software & IA", "completado": True},
        {"id": "li_2", "plataforma": "LinkedIn", "criterio": "Titular optimizado con palabras clave ATS (Ingeniería de Software con IA | Python | FastAPI | ML)", "completado": True},
        {"id": "li_3", "plataforma": "LinkedIn", "criterio": "URL personalizada limpia (/in/jared-valerio-lopez-ai) incluida en el CV", "completado": True},
        {"id": "li_4", "plataforma": "LinkedIn", "criterio": "Sección 'Acerca de' redactada con propuesta de valor y logros cuantificables", "completado": True},
        {"id": "li_5", "plataforma": "LinkedIn", "criterio": "Sección 'Destacados' con demo de ImpulsaTech y certificado relevante", "completado": False},
        {"id": "li_6", "plataforma": "LinkedIn", "criterio": "Red de al menos 50 contactos estratégicos (reclutadores IT y líderes de TECNO SUR S.A.)", "completado": False},
        {"id": "gh_1", "plataforma": "GitHub", "criterio": "README de perfil profesional con stack tecnológico, métricas y contacto directo", "completado": True},
        {"id": "gh_2", "plataforma": "GitHub", "criterio": "Mínimo 3 repositorios fijados (Pinned) de Python/FastAPI/IA con instrucciones claras", "completado": True},
        {"id": "gh_3", "plataforma": "GitHub", "criterio": "Commits semánticos constantes y archivos requirements.txt / arquitectura limpia", "completado": True},
        {"id": "gh_4", "plataforma": "GitHub", "criterio": "Capturas de pantalla o despliegue demostrativo en cada proyecto principal", "completado": False},
    ],
}

DEFAULT_PITCH_STAR: Dict[str, Any] = {
    "empresa_objetivo": "TECNO SUR S.A.",
    "rol_postulado": "Ingeniero de Software con IA",
    "guion_pitch": (
        "Hola, soy Jared Peter Valerio Lopez, especialista en Ingeniería de Software con Inteligencia Artificial formado en SENATI. "
        "Sé que en TECNO SUR S.A. buscan acelerar la transformación digital de sus clientes con soluciones ágiles y confiables. "
        "Me especializo en desarrollar aplicaciones web ligeras y APIs de alto rendimiento con Python, FastAPI y SQL, integrando modelos "
        "predictivos y automatización inteligente que funcionan incluso en infraestructura local optimizada. "
        "En mis proyectos recientes logré reducir hasta en un 40 % los tiempos de consulta y procesamiento manual mediante arquitecturas limpias "
        "y tableros de decisión en tiempo real. Combino rigor técnico, ética en el manejo de datos y mentalidad orientada al negocio. "
        "Me encantaría aportar esta energía e innovación al equipo de ingeniería de TECNO SUR S.A. ¿Conversamos sobre cómo sumar en sus próximos proyectos?"
    ),
    "preguntas_star": [
        {
            "id": 1,
            "competencia": "Arquitectura Ligera & Optimización Técnica",
            "pregunta": "Cuéntame sobre un proyecto donde tuviste que construir una solución tecnológica funcional con recursos limitados de infraestructura.",
            "situacion": "Durante el desarrollo de un prototipo institucional, se requería desplegar una plataforma web de gestión y analítica sin depender de servidores pesados ni licencias cloud costosas.",
            "tarea": "Diseñar e implementar una aplicación Full-Stack rápida, portable y autónoma que pudiera ejecutarse en una sola laptop manteniendo persistencia transaccional y visualización dinámica.",
            "accion": "Estructuré el backend con Python y FastAPI conectado a SQLite embebido con inicialización automática, y construí el frontend con Tailwind CSS y Chart.js consumiendo endpoints REST asíncronos.",
            "resultado": "La plataforma inició en menos de 2 segundos, consumió menos de 80 MB de RAM, alcanzó 100 % de disponibilidad en las pruebas y redujo el tiempo de configuración a cero.",
        },
        {
            "id": 2,
            "competencia": "Aplicación Práctica de Inteligencia Artificial",
            "pregunta": "Describe una ocasión en la que aplicaste modelos de datos o IA para resolver un problema concreto de clasificación o recomendación.",
            "situacion": "Los usuarios evaluados en diagnósticos técnicos recibían puntajes numéricos aislados, pero no sabían qué ruta de capacitación priorizar para cerrar sus brechas.",
            "tarea": "Crear un motor automatizado capaz de detectar brechas críticas y recomendar recursos personalizados de upskilling y reskilling al instante.",
            "accion": "Implementé una lógica de evaluación por ejes con umbral < 3.0 en el backend FastAPI, vinculando cada categoría deficitaria con un catálogo curado de rutas formativas priorizadas por impacto.",
            "resultado": "El 100 % de las brechas detectadas generó planes accionables inmediatos, reduciendo el tiempo de orientación personalizada de horas manuales a milisegundos.",
        },
        {
            "id": 3,
            "competencia": "Trabajo en Equipo Ágil & Resolución de Conflictos",
            "pregunta": "Relata una situación donde surgió un bloqueo o cambio de requerimiento a pocos días de una entrega importante.",
            "situacion": "A 72 horas de la sustentación de un sistema web colaborativo, se detectó que el formato de exportación de reportes se desconfiguraba al imprimir en distintos navegadores.",
            "tarea": "Corregir la generación del documento exportable sin retrasar el cierre de las funcionalidades backend del sprint.",
            "accion": "Coordiné una reunión breve de 15 minutos con el equipo, aislé las hojas de estilo mediante reglas específicas @media print estandarizadas en formato A4 y validé las vistas previas en resoluciones móviles y escritorio.",
            "resultado": "Entregamos el proyecto a tiempo con exportación PDF limpia y compatible con filtros ATS, obteniendo calificación sobresaliente en la revisión técnica.",
        },
        {
            "id": 4,
            "competencia": "Ética Profesional & Calidad de Datos",
            "pregunta": "¿Cómo has garantizado la integridad y uso responsable de la información en tus desarrollos de software o IA?",
            "situacion": "En un proyecto de análisis predictivo con registros de usuarios, existía el riesgo de exponer datos personales identificables durante las pruebas del modelo.",
            "tarea": "Asegurar la privacidad de los registros y validar la calidad de entrada antes del almacenamiento y entrenamiento.",
            "accion": "Anonimicé los campos sensibles en el pipeline de preprocesamiento, implementé validaciones estrictas de esquemas con Pydantic en cada endpoint y documenté las políticas de uso responsable.",
            "resultado": "Se eliminaron por completo las fugas de información sensible en entornos de prueba y se redujeron en un 95 % los errores por datos malformados.",
        },
    ],
}

DEFAULT_METAS_SMART: List[Dict[str, Any]] = [
    {
        "titulo": "Certificación Inglés Técnico B2 para Ingeniería de Software",
        "especifico": "Completar programa intensivo de inglés técnico TI enfocado en speaking para Daily Standups, entrevistas y lectura de documentación Cloud/IA.",
        "medible": "Elevar el promedio del eje Inglés Técnico de 2.5 a >= 4.0 en el autodiagnóstico y aprobar evaluación estandarizada nivel B2.",
        "alcanzable": "Práctica diaria de 45 minutos en plataformas interactivas + 2 sesiones semanales de conversación técnica y redacción de READMEs en inglés.",
        "relevante": "Cierra la principal brecha detectada para asumir proyectos globales y proveedores internacionales en TECNO SUR S.A.",
        "tiempo": "6 meses (Diciembre 2026)",
        "progreso": 45,
        "prioridad": "Alta",
    },
    {
        "titulo": "Despliegue de Portafolio MLOps & FastAPI para TECNO SUR S.A.",
        "especifico": "Publicar 4 proyectos end-to-end en GitHub con FastAPI, Docker, pruebas automatizadas e integración de modelos de IA con documentación ejecutiva.",
        "medible": "4 repositorios con 100 % de cobertura de README técnico, diagramas de arquitectura y demos funcionales en línea.",
        "alcanzable": "Dedicar 6 horas semanales estructurando y refactorizando los mejores proyectos desarrollados en SENATI.",
        "relevante": "Evidencia tangible de competencias prácticas durante el proceso de incorporación y evaluación técnica en TECNO SUR S.A.",
        "tiempo": "3 meses (Septiembre 2026)",
        "progreso": 75,
        "prioridad": "Alta",
    },
    {
        "titulo": "Certificación Oficial Cloud AI / AWS Cloud Practitioner",
        "especifico": "Obtener una certificación oficial en fundamentos Cloud y servicios de Inteligencia Artificial gestionados (AWS o Microsoft Azure AI-900).",
        "medible": "Aprobar el examen oficial con puntaje superior a 800/1000 y publicar la insignia verificable en LinkedIn y CV ATS.",
        "alcanzable": "Estudiar ruta oficial de 40 horas con simulacros semanales de examen y laboratorios gratuitos.",
        "relevante": "Fortalece la capacidad de escalar prototipos locales hacia arquitecturas empresariales híbridas en TECNO SUR S.A.",
        "tiempo": "5 meses (Noviembre 2026)",
        "progreso": 35,
        "prioridad": "Media",
    },
    {
        "titulo": "Posicionamiento de Marca Profesional en LinkedIn",
        "especifico": "Completar al 100 % el checklist de perfil LinkedIn/GitHub y compartir contenido técnico quincenal sobre Python, FastAPI e IA aplicada.",
        "medible": "Alcanzar 100 % en el checklist ImpulsaTech, 6 artículos/publicaciones técnicas y +150 conexiones del sector TI en el sur del país.",
        "alcanzable": "Redactar 1 publicación cada dos semanas documentando aprendizajes reales de proyectos.",
        "relevante": "Incrementa la visibilidad orgánica ante reclutadores y líderes técnicos de TECNO SUR S.A.",
        "tiempo": "4 meses (Octubre 2026)",
        "progreso": 70,
        "prioridad": "Media",
    },
]

DEFAULT_PLAN_CARRERA: List[Dict[str, Any]] = [
    {
        "anio": 1,
        "etapa": "Año 1 (2026): Inserción y Consolidación Técnica",
        "rol_objetivo": "Desarrollador Junior-Mid de Software e IA en TECNO SUR S.A.",
        "hito_principal": "Titulación exitosa en SENATI, incorporación formal al equipo de ingeniería de TECNO SUR S.A. y entrega de los primeros 2 módulos productivos.",
        "acciones_upskilling": "Profundización en FastAPI avanzado, PostgreSQL, Docker, testing con Pytest e Inglés Técnico conversacional hacia nivel B2.",
        "acciones_reskilling": "Adaptación a normativas de gestión de servicios TI (ITIL básico), flujos DevSecOps empresariales y entendimiento funcional de procesos ERP/logísticos.",
        "indicador_exito": "Evaluación de desempeño anual > 90 %, Inglés B2 certificado y 2 soluciones en producción.",
        "progreso": 65,
    },
    {
        "anio": 2,
        "etapa": "Año 2 (2027): Especialización en MLOps y Soluciones Cloud",
        "rol_objetivo": "Ingeniero de Software & Especialista en Integración de IA (Semi-Senior)",
        "hito_principal": "Liderar técnicamente la integración de agentes LLM, RAG corporativo y analítica predictiva para clientes clave de TECNO SUR S.A.",
        "acciones_upskilling": "Arquitecturas Cloud (AWS/Azure), pipelines MLOps (MLflow, CI/CD para modelos), bases vectoriales y optimización de inferencia.",
        "acciones_reskilling": "Formación en Gestión Ágil de Producto Digital (Product Discovery), estimación de costos Cloud (FinOps) y comunicación ejecutiva con clientes.",
        "indicador_exito": "Certificación Cloud Associate/AI Engineer y reducción del 30 % en tiempos de despliegue de modelos.",
        "progreso": 25,
    },
    {
        "anio": 3,
        "etapa": "Año 3 (2028): Liderazgo Técnico y Arquitectura Inteligente",
        "rol_objetivo": "Tech Lead / Arquitecto de Soluciones de Software con IA en TECNO SUR S.A.",
        "hito_principal": "Diseñar estándares de arquitectura de software inteligente de TECNO SUR S.A. y mentorizar a nuevos practicantes provenientes de SENATI.",
        "acciones_upskilling": "Diseño de sistemas distribuidos de alta escala, gobernanza de IA (ISO/IEC 42001) e inglés técnico avanzado C1.",
        "acciones_reskilling": "Desarrollo de competencias de liderazgo de equipos multidisciplinarios, negociación comercial consultiva y dirección de innovación.",
        "indicador_exito": "Liderazgo de célula técnica de +4 desarrolladores y lanzamiento de línea de productos SaaS con IA.",
        "progreso": 10,
    },
]

# Catálogo curado de recursos de Upskilling / Reskilling por eje del autodiagnóstico
CATALOGO_RECURSOS: Dict[str, List[Dict[str, Any]]] = {
    "Competencias Técnicas": [
        {
            "id": "rec_tec_1",
            "categoria": "Competencias Técnicas",
            "tipo": "Upskilling",
            "titulo": "Arquitectura Limpia y Microservicios Asíncronos con FastAPI + Docker",
            "proveedor": "FastAPI Official Docs / TestDriven.io",
            "duracion": "24 horas",
            "nivel": "Intermedio - Avanzado",
            "descripcion": "Domina inyección de dependencias, pruebas con Pytest, autenticación JWT y empaquetado en contenedores ligeros para producción en TECNO SUR S.A.",
            "accion_practica": "Refactorizar una API local agregando suite de tests automatizados y Dockerfile multi-stage.",
            "url": "https://fastapi.tiangolo.com/es/",
        },
        {
            "id": "rec_tec_2",
            "categoria": "Competencias Técnicas",
            "tipo": "Upskilling",
            "titulo": "MLOps Práctico: Del Notebook a Producción con Python y Scikit-learn",
            "proveedor": "DeepLearning.AI / Made With ML",
            "duracion": "30 horas",
            "nivel": "Intermedio",
            "descripcion": "Versionado de modelos, trazabilidad de experimentos, validación de data drift y exposición de inferencia vía REST APIs.",
            "accion_practica": "Desplegar un endpoint de predicción con validación Pydantic y monitoreo de latencia.",
            "url": "https://madewithml.com/",
        },
        {
            "id": "rec_tec_3",
            "categoria": "Competencias Técnicas",
            "tipo": "Reskilling",
            "titulo": "Ingeniería de Sistemas RAG y Agentes Empresariales con LLMs",
            "proveedor": "DeepLearning.AI Short Courses",
            "duracion": "16 horas",
            "nivel": "Aplicado",
            "descripcion": "Transición desde desarrollo tradicional hacia arquitecturas asistidas por IA generativa sobre bases documentales corporativas.",
            "accion_practica": "Construir un asistente de consulta técnica sobre manuales operativos internos.",
            "url": "https://www.deeplearning.ai/short-courses/",
        },
    ],
    "Habilidades Blandas": [
        {
            "id": "rec_bla_1",
            "categoria": "Habilidades Blandas",
            "tipo": "Upskilling",
            "titulo": "Storytelling con Datos y Presentaciones Ejecutivas para Ingenieros",
            "proveedor": "LinkedIn Learning / Coursera",
            "duracion": "12 horas",
            "nivel": "Intermedio",
            "descripcion": "Comunica métricas técnicas de software e IA en términos de ahorro, eficiencia e impacto comercial ante gerencias como TECNO SUR S.A.",
            "accion_practica": "Grabar y cronometrar una defensa ejecutiva de 3 minutos enfocada en beneficios de negocio.",
            "url": "https://www.coursera.org/",
        },
        {
            "id": "rec_bla_2",
            "categoria": "Habilidades Blandas",
            "tipo": "Reskilling",
            "titulo": "Facilitación Ágil Scrum, Negociación de Alcances y Gestión de Stakeholders",
            "proveedor": "Scrum.org Learning Path",
            "duracion": "18 horas",
            "nivel": "Práctico",
            "descripcion": "Desarrolla competencias de coordinación de equipos, priorización de backlog y manejo constructivo de cambios de último minuto.",
            "accion_practica": "Aplicar matriz MoSCoW y retrospectiva estructurada en el siguiente proyecto de equipo.",
            "url": "https://www.scrum.org/pathway/software-developer-learning-path",
        },
    ],
    "Inglés Técnico": [
        {
            "id": "rec_ing_1",
            "categoria": "Inglés Técnico",
            "tipo": "Upskilling",
            "titulo": "English for Software Developers & Daily Standups (Speaking Intensivo)",
            "proveedor": "freeCodeCamp English for Developers / Platzi English Academy",
            "duracion": "36 horas",
            "nivel": "A2 → B2",
            "descripcion": "Entrenamiento específico en vocabulario de ingeniería de software, reportes en Daily Scrum, code reviews y pronunciación de términos cloud/IA.",
            "accion_practica": "Practicar en voz alta 3 actualizaciones tipo Daily Standup en inglés grabándote con el cronómetro de 60s.",
            "url": "https://www.freecodecamp.org/learn/a2-english-for-developers/",
        },
        {
            "id": "rec_ing_2",
            "categoria": "Inglés Técnico",
            "tipo": "Upskilling",
            "titulo": "Technical Writing in English: READMEs, RFCs & API Documentation",
            "proveedor": "Google Technical Writing Courses",
            "duracion": "10 horas",
            "nivel": "B1 → B2",
            "descripcion": "Metodología oficial de Google para redactar documentación de software clara, concisa y estándar internacional en inglés.",
            "accion_practica": "Traducir y optimizar al inglés técnico la documentación de 2 repositorios fijados en GitHub.",
            "url": "https://developers.google.com/tech-writing",
        },
        {
            "id": "rec_ing_3",
            "categoria": "Inglés Técnico",
            "tipo": "Reskilling",
            "titulo": "Simulación de Entrevistas Técnicas Internacionales con método STAR en Inglés",
            "proveedor": "Pramp / Tech Interview Handbook",
            "duracion": "15 horas",
            "nivel": "Intermedio",
            "descripcion": "Adapta tu comunicación profesional al formato de selección global respondiendo casos conductuales y de arquitectura completamente en inglés.",
            "accion_practica": "Redactar y practicar al menos 2 respuestas del Simulador STAR en inglés.",
            "url": "https://www.techinterviewhandbook.org/",
        },
    ],
    "Valores": [
        {
            "id": "rec_val_1",
            "categoria": "Valores",
            "tipo": "Upskilling",
            "titulo": "Ética en Inteligencia Artificial, Gobernanza de Datos y Mitigación de Sesgos",
            "proveedor": "Elements of AI / UNESCO AI Ethics",
            "duracion": "14 horas",
            "nivel": "Fundamental",
            "descripcion": "Principios de transparencia, privacidad por diseño, explicabilidad algorítmica y responsabilidad social en sistemas empresariales.",
            "accion_practica": "Añadir una ficha de uso responsable de datos y ética de IA en tus proyectos de portafolio.",
            "url": "https://www.elementsofai.com/",
        },
        {
            "id": "rec_val_2",
            "categoria": "Valores",
            "tipo": "Reskilling",
            "titulo": "Sostenibilidad Digital y Green Software Engineering",
            "proveedor": "Green Software Foundation (Linux Foundation)",
            "duracion": "8 horas",
            "nivel": "Aplicado",
            "descripcion": "Aprende a diseñar software eficiente en consumo energético y recursos computacionales alineado a objetivos ESG corporativos.",
            "accion_practica": "Medir huella de memoria y optimizar consultas SQL innecesarias en tus prototipos.",
            "url": "https://learn.greensoftware.foundation/",
        },
    ],
}


# =====================================================================
# INICIALIZACIÓN Y SEED DE SQLITE
# =====================================================================


def init_db(force_reset: bool = False) -> None:
    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        cur = conn.cursor()

        if force_reset:
            for tbl in (
                "autodiagnostico",
                "foda",
                "propuesta_valor",
                "cv_perfil",
                "pitch_star",
                "metas_smart",
                "plan_carrera",
            ):
                cur.execute(f"DROP TABLE IF EXISTS {tbl}")

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS autodiagnostico (
                id INTEGER PRIMARY KEY,
                categoria TEXT NOT NULL,
                codigo_categoria TEXT NOT NULL,
                enunciado TEXT NOT NULL,
                puntaje INTEGER NOT NULL CHECK(puntaje BETWEEN 1 AND 5),
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS foda (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                fortalezas TEXT NOT NULL,
                oportunidades TEXT NOT NULL,
                debilidades TEXT NOT NULL,
                amenazas TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS propuesta_valor (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                proposito_3_anios TEXT NOT NULL,
                ventaja_1 TEXT NOT NULL,
                ventaja_2 TEXT NOT NULL,
                ventaja_3 TEXT NOT NULL,
                publico_objetivo TEXT NOT NULL,
                resumen_profesional TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS cv_perfil (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                nombre_completo TEXT NOT NULL,
                titulo_profesional TEXT NOT NULL,
                email TEXT NOT NULL,
                telefono TEXT NOT NULL,
                ubicacion TEXT NOT NULL,
                linkedin_url TEXT NOT NULL,
                github_url TEXT NOT NULL,
                portafolio_url TEXT NOT NULL,
                perfil_ats TEXT NOT NULL,
                experiencia TEXT NOT NULL,
                proyectos_destacados TEXT NOT NULL,
                educacion TEXT NOT NULL,
                habilidades_tecnicas TEXT NOT NULL,
                certificaciones TEXT NOT NULL,
                idiomas TEXT NOT NULL,
                checklist_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS pitch_star (
                id INTEGER PRIMARY KEY CHECK(id = 1),
                empresa_objetivo TEXT NOT NULL,
                rol_postulado TEXT NOT NULL,
                guion_pitch TEXT NOT NULL,
                preguntas_star_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS metas_smart (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                especifico TEXT NOT NULL,
                medible TEXT NOT NULL,
                alcanzable TEXT NOT NULL,
                relevante TEXT NOT NULL,
                tiempo TEXT NOT NULL,
                progreso INTEGER NOT NULL DEFAULT 0,
                prioridad TEXT NOT NULL DEFAULT 'Alta',
                updated_at TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS plan_carrera (
                anio INTEGER PRIMARY KEY CHECK(anio BETWEEN 1 AND 3),
                etapa TEXT NOT NULL,
                rol_objetivo TEXT NOT NULL,
                hito_principal TEXT NOT NULL,
                acciones_upskilling TEXT NOT NULL,
                acciones_reskilling TEXT NOT NULL,
                indicador_exito TEXT NOT NULL,
                progreso INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL
            )
            """
        )

        ts = now_iso()

        # Seed autodiagnostico
        if cur.execute("SELECT COUNT(*) FROM autodiagnostico").fetchone()[0] == 0:
            cur.executemany(
                """
                INSERT INTO autodiagnostico (id, categoria, codigo_categoria, enunciado, puntaje, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        q["id"],
                        q["categoria"],
                        q["codigo_categoria"],
                        q["enunciado"],
                        q["puntaje"],
                        ts,
                    )
                    for q in DEFAULT_AUTODIAGNOSTICO
                ],
            )

        # Seed foda
        if cur.execute("SELECT COUNT(*) FROM foda").fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO foda (id, fortalezas, oportunidades, debilidades, amenazas, updated_at)
                VALUES (1, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_FODA["fortalezas"],
                    DEFAULT_FODA["oportunidades"],
                    DEFAULT_FODA["debilidades"],
                    DEFAULT_FODA["amenazas"],
                    ts,
                ),
            )

        # Seed propuesta_valor
        if cur.execute("SELECT COUNT(*) FROM propuesta_valor").fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO propuesta_valor (
                    id, proposito_3_anios, ventaja_1, ventaja_2, ventaja_3,
                    publico_objetivo, resumen_profesional, updated_at
                )
                VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_PROPUESTA_VALOR["proposito_3_anios"],
                    DEFAULT_PROPUESTA_VALOR["ventaja_1"],
                    DEFAULT_PROPUESTA_VALOR["ventaja_2"],
                    DEFAULT_PROPUESTA_VALOR["ventaja_3"],
                    DEFAULT_PROPUESTA_VALOR["publico_objetivo"],
                    DEFAULT_PROPUESTA_VALOR["resumen_profesional"],
                    ts,
                ),
            )

        # Seed cv_perfil
        if cur.execute("SELECT COUNT(*) FROM cv_perfil").fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO cv_perfil (
                    id, nombre_completo, titulo_profesional, email, telefono, ubicacion,
                    linkedin_url, github_url, portafolio_url, perfil_ats, experiencia,
                    proyectos_destacados, educacion, habilidades_tecnicas, certificaciones,
                    idiomas, checklist_json, updated_at
                )
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_CV_PERFIL["nombre_completo"],
                    DEFAULT_CV_PERFIL["titulo_profesional"],
                    DEFAULT_CV_PERFIL["email"],
                    DEFAULT_CV_PERFIL["telefono"],
                    DEFAULT_CV_PERFIL["ubicacion"],
                    DEFAULT_CV_PERFIL["linkedin_url"],
                    DEFAULT_CV_PERFIL["github_url"],
                    DEFAULT_CV_PERFIL["portafolio_url"],
                    DEFAULT_CV_PERFIL["perfil_ats"],
                    DEFAULT_CV_PERFIL["experiencia"],
                    DEFAULT_CV_PERFIL["proyectos_destacados"],
                    DEFAULT_CV_PERFIL["educacion"],
                    DEFAULT_CV_PERFIL["habilidades_tecnicas"],
                    DEFAULT_CV_PERFIL["certificaciones"],
                    DEFAULT_CV_PERFIL["idiomas"],
                    json.dumps(DEFAULT_CV_PERFIL["checklist"], ensure_ascii=False),
                    ts,
                ),
            )

        # Seed pitch_star
        if cur.execute("SELECT COUNT(*) FROM pitch_star").fetchone()[0] == 0:
            cur.execute(
                """
                INSERT INTO pitch_star (id, empresa_objetivo, rol_postulado, guion_pitch, preguntas_star_json, updated_at)
                VALUES (1, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_PITCH_STAR["empresa_objetivo"],
                    DEFAULT_PITCH_STAR["rol_postulado"],
                    DEFAULT_PITCH_STAR["guion_pitch"],
                    json.dumps(DEFAULT_PITCH_STAR["preguntas_star"], ensure_ascii=False),
                    ts,
                ),
            )

        # Seed metas_smart
        if cur.execute("SELECT COUNT(*) FROM metas_smart").fetchone()[0] == 0:
            cur.executemany(
                """
                INSERT INTO metas_smart (
                    titulo, especifico, medible, alcanzable, relevante,
                    tiempo, progreso, prioridad, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        m["titulo"],
                        m["especifico"],
                        m["medible"],
                        m["alcanzable"],
                        m["relevante"],
                        m["tiempo"],
                        m["progreso"],
                        m["prioridad"],
                        ts,
                    )
                    for m in DEFAULT_METAS_SMART
                ],
            )

        # Seed plan_carrera
        if cur.execute("SELECT COUNT(*) FROM plan_carrera").fetchone()[0] == 0:
            cur.executemany(
                """
                INSERT INTO plan_carrera (
                    anio, etapa, rol_objetivo, hito_principal,
                    acciones_upskilling, acciones_reskilling, indicador_exito, progreso, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        p["anio"],
                        p["etapa"],
                        p["rol_objetivo"],
                        p["hito_principal"],
                        p["acciones_upskilling"],
                        p["acciones_reskilling"],
                        p["indicador_exito"],
                        p["progreso"],
                        ts,
                    )
                    for p in DEFAULT_PLAN_CARRERA
                ],
            )

        conn.commit()


def calcular_resumen_autodiagnostico(rows: List[sqlite3.Row]) -> Dict[str, Any]:
    orden_categorias = [
        "Competencias Técnicas",
        "Habilidades Blandas",
        "Inglés Técnico",
        "Valores",
    ]
    agrupado: Dict[str, List[int]] = {cat: [] for cat in orden_categorias}
    for r in rows:
        cat = r["categoria"]
        agrupado.setdefault(cat, []).append(int(r["puntaje"]))

    promedios: List[Dict[str, Any]] = []
    for cat in orden_categorias:
        valores = agrupado.get(cat, [])
        promedio = round(sum(valores) / len(valores), 2) if valores else 0.0
        promedios.append(
            {
                "categoria": cat,
                "promedio": promedio,
                "brecha": promedio < 3.0,
                "estado": "Brecha prioritaria (< 3.0)"
                if promedio < 3.0
                else ("En consolidación" if promedio < 4.0 else "Fortaleza destacada"),
            }
        )

    global_avg = (
        round(sum(item["promedio"] for item in promedios) / len(promedios), 2)
        if promedios
        else 0.0
    )
    return {"promedios_por_eje": promedios, "promedio_general": global_avg}


# =====================================================================
# APLICACIÓN FASTAPI
# =====================================================================


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(force_reset=False)
    yield


app = FastAPI(
    title="ImpulsaTech – Plataforma Web de Empleabilidad y Marca Profesional (TECNO SUR S.A.)",
    description="Prototipo SENATI de empleabilidad, autodiagnóstico radar, CV ATS, Pitch STAR y plan de carrera.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    with get_connection() as conn:
        tables = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        ]
    return {
        "status": "ok",
        "proyecto": "ImpulsaTech – TECNO SUR S.A.",
        "database": str(DB_PATH.name),
        "db_exists": DB_PATH.exists(),
        "tables": tables,
    }


# 1. AUTODIAGNÓSTICO
@app.get("/api/autodiagnostico")
def obtener_autodiagnostico() -> Dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM autodiagnostico ORDER BY id ASC").fetchall()
    preguntas = [dict(r) for r in rows]
    resumen = calcular_resumen_autodiagnostico(rows)
    updated_at = preguntas[0]["updated_at"] if preguntas else now_iso()
    return {
        "preguntas": preguntas,
        "resumen": resumen,
        "updated_at": updated_at,
    }


@app.post("/api/autodiagnostico")
@app.put("/api/autodiagnostico")
def guardar_autodiagnostico(payload: AutodiagnosticoPayload) -> Dict[str, Any]:
    if not payload.preguntas:
        raise HTTPException(status_code=400, detail="Debe enviar las preguntas del autodiagnóstico.")
    ts = now_iso()
    with get_connection() as conn:
        for q in payload.preguntas:
            conn.execute(
                """
                INSERT INTO autodiagnostico (id, categoria, codigo_categoria, enunciado, puntaje, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    categoria = excluded.categoria,
                    codigo_categoria = excluded.codigo_categoria,
                    enunciado = excluded.enunciado,
                    puntaje = excluded.puntaje,
                    updated_at = excluded.updated_at
                """,
                (q.id, q.categoria, q.codigo_categoria, q.enunciado, q.puntaje, ts),
            )
        conn.commit()
        rows = conn.execute("SELECT * FROM autodiagnostico ORDER BY id ASC").fetchall()

    return {
        "mensaje": "Autodiagnóstico guardado correctamente.",
        "preguntas": [dict(r) for r in rows],
        "resumen": calcular_resumen_autodiagnostico(rows),
        "updated_at": ts,
    }


# 2. MATRIZ FODA
@app.get("/api/foda")
def obtener_foda() -> Dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM foda WHERE id = 1").fetchone()
    return dict(row) if row else {}


@app.post("/api/foda")
@app.put("/api/foda")
def guardar_foda(payload: FodaPayload) -> Dict[str, Any]:
    ts = now_iso()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO foda (id, fortalezas, oportunidades, debilidades, amenazas, updated_at)
            VALUES (1, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                fortalezas = excluded.fortalezas,
                oportunidades = excluded.oportunidades,
                debilidades = excluded.debilidades,
                amenazas = excluded.amenazas,
                updated_at = excluded.updated_at
            """,
            (
                payload.fortalezas,
                payload.oportunidades,
                payload.debilidades,
                payload.amenazas,
                ts,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM foda WHERE id = 1").fetchone()
    return {"mensaje": "Matriz FODA actualizada.", **dict(row)}


# 3. PROPÓSITO Y PROPUESTA DE VALOR
@app.get("/api/propuesta-valor")
def obtener_propuesta_valor() -> Dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM propuesta_valor WHERE id = 1").fetchone()
    return dict(row) if row else {}


@app.post("/api/propuesta-valor")
@app.put("/api/propuesta-valor")
def guardar_propuesta_valor(payload: PropuestaValorPayload) -> Dict[str, Any]:
    ts = now_iso()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO propuesta_valor (
                id, proposito_3_anios, ventaja_1, ventaja_2, ventaja_3,
                publico_objetivo, resumen_profesional, updated_at
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                proposito_3_anios = excluded.proposito_3_anios,
                ventaja_1 = excluded.ventaja_1,
                ventaja_2 = excluded.ventaja_2,
                ventaja_3 = excluded.ventaja_3,
                publico_objetivo = excluded.publico_objetivo,
                resumen_profesional = excluded.resumen_profesional,
                updated_at = excluded.updated_at
            """,
            (
                payload.proposito_3_anios,
                payload.ventaja_1,
                payload.ventaja_2,
                payload.ventaja_3,
                payload.publico_objetivo,
                payload.resumen_profesional,
                ts,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM propuesta_valor WHERE id = 1").fetchone()
    return {"mensaje": "Propuesta de valor guardada.", **dict(row)}


# 4. CV ATS Y CHECKLIST LINKEDIN/GITHUB
def _serializar_cv_row(row: sqlite3.Row) -> Dict[str, Any]:
    data = dict(row)
    checklist = json.loads(data.pop("checklist_json", "[]"))
    completados = sum(1 for item in checklist if item.get("completado"))
    porcentaje = round((completados / len(checklist)) * 100) if checklist else 0
    data["checklist"] = checklist
    data["cumplimiento_checklist"] = porcentaje
    return data


@app.get("/api/cv-perfil")
def obtener_cv_perfil() -> Dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM cv_perfil WHERE id = 1").fetchone()
    return _serializar_cv_row(row) if row else {}


@app.post("/api/cv-perfil")
@app.put("/api/cv-perfil")
def guardar_cv_perfil(payload: CvPerfilPayload) -> Dict[str, Any]:
    ts = now_iso()
    checklist_str = json.dumps([c.model_dump() for c in payload.checklist], ensure_ascii=False)
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO cv_perfil (
                id, nombre_completo, titulo_profesional, email, telefono, ubicacion,
                linkedin_url, github_url, portafolio_url, perfil_ats, experiencia,
                proyectos_destacados, educacion, habilidades_tecnicas, certificaciones,
                idiomas, checklist_json, updated_at
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                nombre_completo = excluded.nombre_completo,
                titulo_profesional = excluded.titulo_profesional,
                email = excluded.email,
                telefono = excluded.telefono,
                ubicacion = excluded.ubicacion,
                linkedin_url = excluded.linkedin_url,
                github_url = excluded.github_url,
                portafolio_url = excluded.portafolio_url,
                perfil_ats = excluded.perfil_ats,
                experiencia = excluded.experiencia,
                proyectos_destacados = excluded.proyectos_destacados,
                educacion = excluded.educacion,
                habilidades_tecnicas = excluded.habilidades_tecnicas,
                certificaciones = excluded.certificaciones,
                idiomas = excluded.idiomas,
                checklist_json = excluded.checklist_json,
                updated_at = excluded.updated_at
            """,
            (
                payload.nombre_completo,
                payload.titulo_profesional,
                payload.email,
                payload.telefono,
                payload.ubicacion,
                payload.linkedin_url,
                payload.github_url,
                payload.portafolio_url,
                payload.perfil_ats,
                payload.experiencia,
                payload.proyectos_destacados,
                payload.educacion,
                payload.habilidades_tecnicas,
                payload.certificaciones,
                payload.idiomas,
                checklist_str,
                ts,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM cv_perfil WHERE id = 1").fetchone()
    return {"mensaje": "CV ATS y Checklist actualizados.", **_serializar_cv_row(row)}


# 5. ELEVATOR PITCH Y SIMULADOR STAR
def _serializar_pitch_row(row: sqlite3.Row) -> Dict[str, Any]:
    data = dict(row)
    data["preguntas_star"] = json.loads(data.pop("preguntas_star_json", "[]"))
    return data


@app.get("/api/pitch-star")
def obtener_pitch_star() -> Dict[str, Any]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM pitch_star WHERE id = 1").fetchone()
    return _serializar_pitch_row(row) if row else {}


@app.post("/api/pitch-star")
@app.put("/api/pitch-star")
def guardar_pitch_star(payload: PitchStarPayload) -> Dict[str, Any]:
    ts = now_iso()
    star_str = json.dumps([p.model_dump() for p in payload.preguntas_star], ensure_ascii=False)
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO pitch_star (id, empresa_objetivo, rol_postulado, guion_pitch, preguntas_star_json, updated_at)
            VALUES (1, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                empresa_objetivo = excluded.empresa_objetivo,
                rol_postulado = excluded.rol_postulado,
                guion_pitch = excluded.guion_pitch,
                preguntas_star_json = excluded.preguntas_star_json,
                updated_at = excluded.updated_at
            """,
            (payload.empresa_objetivo, payload.rol_postulado, payload.guion_pitch, star_str, ts),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM pitch_star WHERE id = 1").fetchone()
    return {"mensaje": "Elevator Pitch y Simulador STAR guardados.", **_serializar_pitch_row(row)}


# 6. METAS SMART
@app.get("/api/metas-smart")
def obtener_metas_smart() -> Dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM metas_smart ORDER BY id ASC").fetchall()
    metas = [dict(r) for r in rows]
    avance_promedio = round(sum(m["progreso"] for m in metas) / len(metas)) if metas else 0
    return {"metas": metas, "avance_promedio": avance_promedio}


@app.post("/api/metas-smart")
def crear_meta_smart(meta: MetaSmartItem) -> Dict[str, Any]:
    ts = now_iso()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO metas_smart (
                titulo, especifico, medible, alcanzable, relevante,
                tiempo, progreso, prioridad, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                meta.titulo,
                meta.especifico,
                meta.medible,
                meta.alcanzable,
                meta.relevante,
                meta.tiempo,
                meta.progreso,
                meta.prioridad,
                ts,
            ),
        )
        conn.commit()
        nuevo_id = cur.lastrowid
        row = conn.execute("SELECT * FROM metas_smart WHERE id = ?", (nuevo_id,)).fetchone()
    return {
        "mensaje": "Meta SMART creada.",
        "id": nuevo_id,
        "meta": dict(row) if row else None,
        **obtener_metas_smart(),
    }


@app.put("/api/metas-smart")
def guardar_metas_smart_bulk(payload: MetasSmartBulkPayload) -> Dict[str, Any]:
    ts = now_iso()
    with get_connection() as conn:
        conn.execute("DELETE FROM metas_smart")
        for m in payload.metas:
            conn.execute(
                """
                INSERT INTO metas_smart (
                    titulo, especifico, medible, alcanzable, relevante,
                    tiempo, progreso, prioridad, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    m.titulo,
                    m.especifico,
                    m.medible,
                    m.alcanzable,
                    m.relevante,
                    m.tiempo,
                    m.progreso,
                    m.prioridad,
                    ts,
                ),
            )
        conn.commit()
    return {"mensaje": "Metas SMART actualizadas.", **obtener_metas_smart()}


@app.delete("/api/metas-smart/{meta_id}")
def eliminar_meta_smart(meta_id: int) -> Dict[str, Any]:
    with get_connection() as conn:
        cur = conn.execute("DELETE FROM metas_smart WHERE id = ?", (meta_id,))
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Meta SMART no encontrada.")
    return {"mensaje": "Meta SMART eliminada.", **obtener_metas_smart()}


# 7. PLAN DE CARRERA A 3 AÑOS
@app.get("/api/plan-carrera")
def obtener_plan_carrera() -> Dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM plan_carrera ORDER BY anio ASC").fetchall()
    etapas = [dict(r) for r in rows]
    avance_global = round(sum(e["progreso"] for e in etapas) / len(etapas)) if etapas else 0
    return {"etapas": etapas, "avance_global": avance_global}


@app.post("/api/plan-carrera")
@app.put("/api/plan-carrera")
def guardar_plan_carrera(payload: PlanCarreraPayload) -> Dict[str, Any]:
    ts = now_iso()
    with get_connection() as conn:
        for etapa in payload.etapas:
            conn.execute(
                """
                INSERT INTO plan_carrera (
                    anio, etapa, rol_objetivo, hito_principal,
                    acciones_upskilling, acciones_reskilling, indicador_exito, progreso, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(anio) DO UPDATE SET
                    etapa = excluded.etapa,
                    rol_objetivo = excluded.rol_objetivo,
                    hito_principal = excluded.hito_principal,
                    acciones_upskilling = excluded.acciones_upskilling,
                    acciones_reskilling = excluded.acciones_reskilling,
                    indicador_exito = excluded.indicador_exito,
                    progreso = excluded.progreso,
                    updated_at = excluded.updated_at
                """,
                (
                    etapa.anio,
                    etapa.etapa,
                    etapa.rol_objetivo,
                    etapa.hito_principal,
                    etapa.acciones_upskilling,
                    etapa.acciones_reskilling,
                    etapa.indicador_exito,
                    etapa.progreso,
                    ts,
                ),
            )
        conn.commit()
    return {"mensaje": "Plan de carrera a 3 años guardado.", **obtener_plan_carrera()}


# 8. MOTOR DE RECOMENDACIONES POR BRECHA (< 3.0)
@app.get("/api/recomendaciones")
def obtener_recomendaciones() -> Dict[str, Any]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM autodiagnostico ORDER BY id ASC").fetchall()

    resumen = calcular_resumen_autodiagnostico(rows)
    promedios_map = {item["categoria"]: item["promedio"] for item in resumen["promedios_por_eje"]}

    categorias_en_brecha = [
        item for item in resumen["promedios_por_eje"] if item["promedio"] < 3.0
    ]

    recomendaciones_prioritarias: List[Dict[str, Any]] = []
    catalogo_completo: List[Dict[str, Any]] = []

    for categoria, recursos in CATALOGO_RECURSOS.items():
        puntaje_cat = promedios_map.get(categoria, 0.0)
        es_brecha = puntaje_cat < 3.0
        for rec in recursos:
            item_enriquecido = {
                **rec,
                "puntaje_actual": puntaje_cat,
                "es_brecha": es_brecha,
                "prioridad": "URGENTE (Brecha < 3.0)"
                if es_brecha
                else ("REFORZAMIENTO (3.0 - 3.9)" if puntaje_cat < 4.0 else "MAESTRÍA (>= 4.0)"),
            }
            catalogo_completo.append(item_enriquecido)
            if es_brecha:
                recomendaciones_prioritarias.append(item_enriquecido)

    # Ordenar catálogo completo poniendo primero las brechas detectadas (< 3.0) y puntajes menores
    catalogo_completo.sort(key=lambda x: (not x["es_brecha"], x["puntaje_actual"]))

    return {
        "umbral_brecha": 3.0,
        "total_brechas_detectadas": len(categorias_en_brecha),
        "categorias_en_brecha": categorias_en_brecha,
        "resumen_ejes": resumen["promedios_por_eje"],
        "promedio_general": resumen["promedio_general"],
        "recomendaciones": recomendaciones_prioritarias,
        "catalogo_completo": catalogo_completo,
    }


@app.post("/api/reset-demo")
def restaurar_datos_demo() -> Dict[str, Any]:
    init_db(force_reset=True)
    return {
        "mensaje": "Datos de demostración de Jared Peter Valerio Lopez restaurados con éxito."
    }


# =====================================================================
# ARCHIVOS ESTÁTICOS E INTERFAZ PRINCIPAL
# =====================================================================

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def servir_interfaz() -> FileResponse:
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="No se encontró static/index.html")
    return FileResponse(index_file)
