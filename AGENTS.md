# AGENTS.md - Tablero Kanban Multi-Proyecto

## 📋 Resumen del Proyecto

Aplicación web Kanban multi-proyecto con:
- **Backend**: FastAPI (Python)
- **Frontend**: HTMX 2 + Jinja2 templates
- **Estilos**: TailwindCSS vía CDN (tema oscuro)
- **Almacenamiento**: SQLite3 (archivo `kanban.db`)
- **Puerto**: 8002
- **Arquitectura**: Server-side rendering con partials HTMX

---

## 🛠 Stack Tecnológico

| Componente | Tecnología | Versión/Detalle |
|------------|------------|-----------------|
| Backend | FastAPI | 0.109+ |
| Server | Uvicorn | --host 0.0.0.0 --port 8002 |
| Templates | Jinja2 | Incluido en FastAPI |
| Frontend Interactividad | HTMX | 2.0.4 (CDN) |
| Estilos | TailwindCSS | CDN con config custom dark theme |
| Drag & Drop | HTML5 Native API | + HTMX AJAX para sync servidor |
| Entorno | Termux / Python | 3.14 |

---

## 🏗 Estructura del Proyecto

```
tablero_kanban/
├── main.py                 # FastAPI app - todas las rutas + SQLite helpers
├── kanban.db               # Base de datos SQLite (se crea automáticamente)
├── templates/
│   ├── projects_list.html  # Landing page - lista de proyectos
│   ├── project_board.html  # Vista Kanban de un proyecto
│   └── partials/
│       ├── project_card.html      # Tarjeta proyecto (con contador + barra progreso)
│       ├── project_edit_form.html # Formulario editar proyecto
│       ├── task_card.html         # Tarjeta tarea (view mode + dbl-click edit)
│       └── task_edit_form.html    # Formulario edición tarea
├── uvicorn.log             # Logs del servidor
└── AGENTS.md               # Este archivo
```

---

## 🚀 Endpoints Principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Landing page - lista proyectos |
| POST | `/projects` | Crear proyecto |
| DELETE | `/projects/{id}` | Eliminar proyecto |
| GET | `/projects/{id}/kanban` | Tablero Kanban del proyecto |
| POST | `/projects/{id}/tasks` | Crear tarea (default: backlog) |
| GET | `/projects/{id}/tasks/{tid}/edit` | Formulario editar tarea (dbl-click) |
| PUT | `/projects/{id}/tasks/{tid}` | Guardar edición tarea |
| GET | `/projects/{id}/tasks/{tid}/view` | Volver a vista tarea (cancelar) |
| DELETE | `/projects/{id}/tasks/{tid}` | Eliminar tarea |
| PUT | `/projects/{id}/tasks/{tid}/move` | Mover tarea (drag & drop) |
| GET | `/projects/{id}/edit` | Formulario editar proyecto |
| PUT | `/projects/{id}` | Actualizar proyecto (guardar cambios) |
| GET | `/projects/{id}/view` | Volver a vista proyecto (cancelar) |

---

## 📦 Modelos de Datos (Pydantic)

```python
class Task(BaseModel):
    id: str              # t1, t2, t3...
    title: str
    description: str
    status: str          # backlog, todo, doing, done

class Project(BaseModel):
    id: str              # UUID corto (8 chars)
    name: str
    description: str
    tasks: list = []     # Lista de Task objects
```

**Storage**: `projects_db: dict[str, Project] = {}`

---

## 🎨 Columnas Kanban (orden fijo)

| ID | Nombre | Color | Clase Border |
|----|--------|-------|--------------|
| `backlog` | Backlog | Gris | `border-gray-600` |
| `todo` | Por Hacer | Azul | `border-blue-500` |
| `doing` | En Progreso | Ámbar | `border-amber-500` |
| `done` | Completado | Verde | `border-green-500` |

---

## ✅ Funcionalidades Implementadas

### Proyecto (Landing Page)
- [x] Listar proyectos en grid responsive (1 col móvil, 2 tablet, 3 desktop)
- [x] Crear proyecto (modal HTMX)
- [x] **Eliminar proyecto** (botón 🗑️ en hover de tarjeta + confirmación)
- [x] **Editar proyecto** (botón ✏️ en hover → formulario inline → guardar/cancelar)
- [x] **Contador de tareas totales** por proyecto
- [x] **Contador de tareas completadas** (en verde)
- [x] **Barra de progreso visual** con porcentaje
- [x] Click en tarjeta → navega a `/projects/{id}/kanban`

### Tablero Kanban (Mobile-First)
- [x] 4 columnas con colores distintivos
- [x] Grid responsive: 1 col móvil, 2 tablet, 4 desktop
- [x] Drag & Drop nativo entre columnas
- [x] Sync servidor via HTMX AJAX (`PUT /move`)
- [x] Contadores por columna (actualización dinámica JS)

### Tareas
- [x] Crear tarea → siempre en **Backlog** (campo hidden `status=backlog`)
- [x] Editar tarea: **doble clic** → formulario inline
- [x] Guardar edición (PUT) → vuelve a vista
- [x] Cancelar edición → vuelve a vista
- [x] Eliminar tarea (botón ✕ en hover)
- [x] Mover entre columnas (drag & drop)

### Persistencia
- [x] SQLite3 database (`kanban.db`)
- [x] Auto-inicialización de tablas al arrancar
- [x] Foreign keys con CASCADE DELETE (borrar proyecto borra tareas)
- [x] IDs de tarea auto-incrementales basados en MAX id existente

### UI/UX
- [x] Tema oscuro completo (Tailwind custom grays: 850, 900, 950)
- [x] Mobile-first responsive design
- [x] Modales centrados con backdrop blur
- [x] Transiciones y hover states
- [x] Focus rings accesibles (indigo-500)

---

## 🐛 Problemas Conocidos / Pendientes

| Issue | Estado | Notas |
|-------|--------|-------|
| Persistencia datos | ✅ Resuelto | SQLite3 - persiste entre reinicios |
| Editar proyecto | ✅ Resuelto | Formulario inline con nombre y descripción |
| Filtros/búsqueda tareas | ⏳ Pendiente | En tablero |
| Auth multi-usuario | ⏳ Pendiente | No hay usuarios |
| WebSocket real-time | ⏳ Pendiente | Colaboración multi-usuario |
| Tests automatizados | ⏳ Pendiente | - |

---

## 🔧 Comandos Útiles

```bash
# Iniciar servidor (background)
pkill -f "uvicorn main:app" && nohup uvicorn main:app --host 0.0.0.0 --port 8002 > uvicorn.log 2>&1 &

# Ver logs
tail -f uvicorn.log

# Test rápido API
curl -s -X POST http://127.0.0.1:8002/projects -d "name=Test&description=Desc" -H "Content-Type: application/x-www-form-urlencoded"
curl -s -X POST http://127.0.0.1:8002/projects/{id}/tasks -d "title=Tarea&description=Desc" -H "Content-Type: application/x-www-form-urlencoded"

# Ver IP LAN
ip addr show | grep "inet.*brd"
# Acceso LAN: http://192.168.x.x:8002

# Inspeccionar BD directamente
sqlite3 kanban.db ".tables"
sqlite3 kanban.db "SELECT * FROM projects;"
sqlite3 kanban.db "SELECT * FROM tasks;"
```

---

## 📝 Instrucciones para Mantener este Archivo

**CADA VEZ QUE SE HAGA UN CAMBIO SIGNIFICATIVO EN EL PROYECTO, ACTUALIZA ESTE ARCHIVO:**

1. **Nueva funcionalidad** → Agregar a "✅ Funcionalidades Implementadas"
2. **Bug fix importante** → Documentar en "🐛 Problemas Conocidos" (mover a resueltos)
3. **Cambio en API/endpoints** → Actualizar tabla "🚀 Endpoints Principales"
4. **Cambio en modelos** → Actualizar "📦 Modelos de Datos"
5. **Nueva dependencia/config** → Actualizar "🛠 Stack Tecnológico"
6. **Decisión arquitectónica** → Añadir nota en sección relevante

**Formato**: Usa checkboxes `[x]` para completado, `[ ]` para pendiente, `[~]` para en progreso.

---

## 📌 Contexto Crítico para Recuperar Hilo

- **Archivo principal**: `main.py` - rutas, modelos, helpers SQLite
- **Base de datos**: `kanban.db` - SQLite3, se crea automáticamente
- **Templates base**: `projects_list.html`, `project_board.html`
- **Partials**: En `templates/partials/` - se renderizan via `TemplateResponse`
- **HTMX flow**: Todo es server-side rendering + partial swaps
- **Drag & Drop**: JS nativo + `htmx.ajax()` para sync servidor
- **IDs**: Proyectos = UUID[8], Tareas = `t{N}` (basado en MAX id en BD)
- **Server**: Puerto 8002, host 0.0.0.0 (accesible LAN)
- **DB Helpers**: `db_get_project`, `db_create_project`, `db_update_project`, `db_delete_project`, `db_get_tasks`, `db_create_task`, `db_update_task`, `db_move_task`, `db_delete_task`, `db_get_project_with_tasks`, `get_next_task_id`

---

## 🕐 Última Actualización

**Fecha**: 2025-01-15
**Cambios recientes**:
- **Editar/Eliminar proyecto** - botones en hover + formulario inline
- **Migración a SQLite3** - persistencia completa entre reinicios
- Eliminado selector de estado en creación de tareas (siempre backlog)
- Agregado contador tareas + barra progreso % en tarjetas proyecto
- Mobile-first grid en landing y tablero
- Fix: botón "+ Tarea" llamaba a función incorrecta
- Tema oscuro Tailwind customizado