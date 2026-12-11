# Tablero Kanban - FastAPI + HTMX 2 + TailwindCSS

Aplicación web Kanban con Drag & Drop utilizando FastAPI como backend, Jinja2 para plantillas, HTMX 2 para interactividad sin frameworks JS pesados y TailwindCSS para estilos.

## Características

- 📋 Cuatro columnas: Backlog, Por Hacer, En Progreso, Completado
- 🎨 Tema oscuro
- 🟢 Columna "Completado" con borde verde y hover effect
- 🔶 Columna "En Progreso" con borde ámbar
- 🔵 Columna "Por Hacer" con borde azul
- 📦 Contador automático de tareas por columna
- 📁 Diseño responsivo con TailwindCSS
- 🖱️ Drag & Drop interactivo (HTML5 DnD + HTMX AJAX)
- ➕ Crear nuevas tareas vía modal con selector de estado inicial
- 🚀 Rápido y ligero gracias a HTMX 2

## Colores por Columna

| Columna  | Propiedad CSS | Color | Hover Effect |
|----------|---------------|-------|--------------|
| Backlog  | `border-gray-600` | Gris | `bg-gray-700/20`
| Por Hacer | `border-blue-500` | Azul | `bg-blue-900/20`
| En Progreso | `border-amber-500` | Ámbar | `bg-amber-900/20`
| Completado | `border-green-500` | Verde | `bg-green-900/20` |

## Instalación

```bash
# Instalar dependencias
pip install fastapi uvicorn pydantic jinja2 python-multipart h11
```

## Ejecutar servidor

```bash
uvicorn main:app --host 0.0.0.0 --port 8002
```

## Acceso

Abre tu navegador en: `http://0.0.0.1:8002`

## Tecnologías utilizadas

- **FastAPI**: Framework web Python
- **Jinja2**: Motor de plantillas para HTML
- **HTMX 2**: Biblioteca de interactividad hática
- **TailwindCSS**: Estilos CSS utilitarios (CDN)
- **Uvicorn**: ASGI server
# tablero_kanban
