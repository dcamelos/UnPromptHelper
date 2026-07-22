# 🚀 UnPromptHelper

**UnPromptHelper** es un asistente inteligente para la optimización de prompts mediante Inteligencia Artificial. Su objetivo es ayudar a los usuarios a transformar ideas generales en prompts estructurados, claros y profesionales mediante una conversación guiada con un agente basado en modelos de lenguaje.

El sistema interactúa con el usuario para recopilar información relevante, generar un prompt optimizado y proporcionar un análisis sobre las mejoras realizadas.

---

## ✨ Características

- 🤖 Asistente conversacional para la construcción de prompts.
- 🧠 Optimización automática de prompts mediante IA.
- 📋 Resumen de la solicitud del usuario.
- ✨ Generación de prompts estructurados y profesionales.
- 📊 Análisis del prompt generado.
- 🐳 Despliegue completo mediante Docker Compose.

---

## 🛠️ Tecnologías utilizadas

### Frontend
- Next.js
- React
- TypeScript
- Tailwind CSS
- CopilotKit

### Backend
- Python
- LangGraph
- CopilotKit Runtime
- Google Gemini API

### Contenedores
- Docker
- Docker Compose

---

# ⚙️ Requisitos

Antes de ejecutar el proyecto asegúrese de tener instalado:

- Docker Desktop
- Docker Compose

---

# 🔑 Configuración

El proyecto utiliza la API de Google Gemini.

## 1. Obtener una API Key

Ingrese al siguiente enlace:

https://aistudio.google.com/api-keys

Inicie sesión con su cuenta de Google y genere una nueva API Key.

---

## 2. Crear el archivo `.env`

Dentro de la carpeta:

```
prompt-agent/
```

cree un archivo llamado:

```
.env
```

con el siguiente contenido:

```env
GOOGLE_API_KEY=TU_API_KEY
```

Reemplace `TU_API_KEY` por la clave obtenida anteriormente.

---

# ▶️ Ejecución del proyecto

Desde la raíz del proyecto ejecute:

```bash
docker compose up --build
```

La primera ejecución puede tardar algunos minutos debido a la construcción de las imágenes de Docker.

---

## Acceso a la aplicación

Una vez que todos los contenedores estén en ejecución, abra su navegador y acceda a:

```
http://localhost:3000
```

---

# 🧑‍💻 Integrantes

**Grupo: UnPromptHelper**

- David Fernando Benjumea Mora
- David Andrés Camelo Suárez
- Sergio Ivan Motta Doncel
- Daniel Santiago Ramírez Rocha

---

# 📷 Vista general

La aplicación permite:

- conversar con un agente especializado en Prompt Engineering;
- recopilar automáticamente la información necesaria;
- generar un prompt optimizado;
- visualizar un análisis sobre las mejoras realizadas.
