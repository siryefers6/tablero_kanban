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
- **SHA256**: Hashing de contraseñas para seguridad

---

## 🔐 Sistema de Login

### Configuración de usuario

El tablero incluye un sistema de autenticación sencillo. Para configurar tus credenciales:

1. **Genera el hash de tu contraseña**:
   ```bash
   python3 -c "import hashlib; print(hashlib.sha256('tu_password'.encode()).hexdigest())"
   ```

2. **Edita `config.py`** con tus credenciales:
   ```python
   USERNAME = "tu_usuario"
   PASSWORD_HASH = "el_hash_que_generaste"
   ```

3. **Inicia el servidor**:
   ```bash
   cd tablero_kanban && uvicorn main:app --host 0.0.0.0 --port 8002
   ```

4. **Accede e inicia sesión**:
   - Login: `http://127.0.0.1:8002/login`
   - Panel: `http://127.0.0.1:8002/`

### Credenciales por defecto

- Usuario: `admin`
- Contraseña: `admin`
- Hash SHA256: `8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918`

### Funcionamiento

- El sistema utiliza cookies para mantener la sesión
- Las rutas protegidas verifican las credenciales antes de cargar
- Puedes cerrar sesión con el botón en el menú o acceder a `http://127.0.0.1:8002/logout`

---

## 📋 Funcionalidades Implementadas

### Autenticación y Seguridad
- [x] **Sistema de login** - Formulario de autenticación con verificación de credenciales
- [x] **Configuración de usuario** - Archivo `config.py` para personalizar usuario/contraseña
- [x] **Protección de rutas** - Todas las rutas requieren autenticación
- [x] **Logout** - Cerrar sesión disponible en el panel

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
- [x] **Persistencia credenciales de login** - Configurable vía `config.py`

### UI/UX
- [x] Tema oscuro completo (Tailwind custom grays: 850, 900, 950)
- [x] Mobile-first responsive design
- [x] Modales centrados con backdrop blur
- [x] Transiciones y hover states
- [x] Focus rings accesibles (indigo-500)
