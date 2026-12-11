from fastapi import FastAPI, Form, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
import uuid
import sqlite3
from contextlib import contextmanager
from typing import Optional, List
import json
import hashlib
import os

app = FastAPI(title="Proyecto Kanban - FastAPI + HTMX 2 + TailwindCSS + SQLite")

# ============================================================
# CONFIGURACIÓN DE SEGURIDAD
# ============================================================

# Cargar configuración de usuario desde variables de entorno o archivo
USERNAME = os.getenv("KANBAN_USERNAME", "admin")
USER_PASSWORD_HASH = os.getenv("KANBAN_PASSWORD_HASH", "")

# Si no hay hash en env, intentar cargar desde archivo config
if not USER_PASSWORD_HASH:
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.py")
    if os.path.exists(config_path):
        from config import USERNAME as CV_USERNAME, PASSWORD_HASH as CV_PASSWORD_HASH
        USERNAME = CV_USERNAME
        USER_PASSWORD_HASH = CV_PASSWORD_HASH

# Verificar credenciales simples
def verify_credentials(username: str, password: str) -> bool:
    """Verificar usuario y contraseña directamente"""
    if username == USERNAME and hash_password(password) == USER_PASSWORD_HASH:
        return True
    return False

# Hash para comparar contraseñas (usando SHA256 simple)
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# Obtener nombre de usuario autenticado de las cookies
def get_authenticated_username(request: Request) -> Optional[str]:
    """Obtener el nombre de usuario de las cookies si está autenticado"""
    username = request.cookies.get("username")
    if username and username == USERNAME:
        return username
    return None

# Dependency para inyectar el usuario en las rutas
def get_current_user(request: Request):
    """Dependency que inyecta el usuario autenticado o levanta 401"""
    username = get_authenticated_username(request)
    if not username:
        from fastapi import HTTPException
        raise HTTPException(status_code=401, detail="No autenticado")
    return username

# ============================================================
# BASE DE DATOS SQLite
# ============================================================
DB_PATH = "kanban.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Inicializa la base de datos con las tablas necesarias"""
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT DEFAULT ''
            );
            
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            );
            
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'backlog',
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );
            
            CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id);
            CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
        """)
        conn.commit()

# Inicializar al arrancar
init_db()

# ============================================================
# MODELOS PYDANTIC
# ============================================================
class Task(BaseModel):
    id: str
    title: str
    description: str
    status: str  # 'backlog', 'todo', 'doing', 'done'

class Project(BaseModel):
    id: str
    name: str
    description: str

class ProjectWithTasks(Project):
    tasks: List[Task] = []

# ============================================================
# HELPERS DE BASE DE DATOS
# ============================================================
def db_get_project(project_id: str) -> Optional[Project]:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if row:
            return Project(id=row["id"], name=row["name"], description=row["description"])
    return None

def db_get_projects() -> List[Project]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY name").fetchall()
        return [Project(id=r["id"], name=r["name"], description=r["description"]) for r in rows]

def db_create_project(project_id: str, name: str, description: str) -> Project:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO projects (id, name, description) VALUES (?, ?, ?)",
            (project_id, name, description)
        )
        conn.commit()
    return Project(id=project_id, name=name, description=description)

def db_update_project(project_id: str, name: str, description: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE projects SET name = ?, description = ? WHERE id = ?",
            (name, description, project_id)
        )
        conn.commit()
        return cursor.rowcount > 0

def db_delete_project(project_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
        return cursor.rowcount > 0

def db_get_tasks(project_id: str) -> List[Task]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE project_id = ? ORDER BY id", (project_id,)
        ).fetchall()
        return [Task(id=r["id"], title=r["title"], description=r["description"], status=r["status"]) for r in rows]

def db_get_task(project_id: str, task_id: str) -> Optional[Task]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM tasks WHERE project_id = ? AND id = ?", (project_id, task_id)
        ).fetchone()
        if row:
            return Task(id=row["id"], title=row["title"], description=row["description"], status=row["status"])
    return None

def db_create_task(project_id: str, task_id: str, title: str, description: str, status: str) -> Task:
    with get_db() as conn:
        conn.execute(
            "INSERT INTO tasks (id, project_id, title, description, status) VALUES (?, ?, ?, ?, ?)",
            (task_id, project_id, title, description, status)
        )
        conn.commit()
    return Task(id=task_id, title=title, description=description, status=status)

def db_update_task(project_id: str, task_id: str, title: str, description: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE tasks SET title = ?, description = ? WHERE project_id = ? AND id = ?",
            (title, description, project_id, task_id)
        )
        conn.commit()
        return cursor.rowcount > 0

def db_move_task(project_id: str, task_id: str, status: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute(
            "UPDATE tasks SET status = ? WHERE project_id = ? AND id = ?",
            (status, project_id, task_id)
        )
        conn.commit()
        return cursor.rowcount > 0

def db_delete_task(project_id: str, task_id: str) -> bool:
    with get_db() as conn:
        cursor = conn.execute(
            "DELETE FROM tasks WHERE project_id = ? AND id = ?", (project_id, task_id)
        )
        conn.commit()
        return cursor.rowcount > 0

def db_get_project_with_tasks(project_id: str) -> Optional[ProjectWithTasks]:
    project = db_get_project(project_id)
    if not project:
        return None
    tasks = db_get_tasks(project_id)
    return ProjectWithTasks(id=project.id, name=project.name, description=project.description, tasks=tasks)

# ============================================================
# CONSTANTES
# ============================================================
COLUMNS = {
    "backlog": "Backlog",
    "todo": "Por Hacer",
    "doing": "En Progreso",
    "done": "Completado"
}

# Contador global para IDs de tareas (se persiste en DB)
def get_next_task_id() -> str:
    with get_db() as conn:
        # Obtener el mayor número de tarea existente
        row = conn.execute("SELECT MAX(id) as max_id FROM tasks WHERE id LIKE 't%'").fetchone()
        if row and row["max_id"]:
            try:
                next_num = int(row["max_id"][1:]) + 1
            except ValueError:
                next_num = 1
        else:
            next_num = 1
        return f"t{next_num}"

templates = Jinja2Templates(directory="templates")

# ============================================================
# RUTAS DE AUTENTICACIÓN
# ============================================================

@app.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    """Mostrar formulario de login"""
    error = request.query_params.get("error", None)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": error}
    )

@app.post("/login", response_class=HTMLResponse)
async def login(request: Request, username: str = Form(...), password: str = Form(...)):
    """Procesar login"""
    if verify_credentials(username, password):
        # Crear respuesta y establecer cookies
        response = HTMLResponse(content="<p>Login exitoso</p>")
        response.set_cookie("username", username, httponly=True, secure=False, samesite="lax")
        response.set_cookie("logged_in", "true", httponly=True, secure=False, samesite="lax")
        return RedirectResponse(url="/", status_code=302)
    
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Usuario o contraseña incorrectos"}
    )

@app.get("/logout")
async def logout(request: Request, response: Response):
    """Cerrar sesión"""
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("username")
    response.delete_cookie("password")
    return response

# Middleware simple para proteger rutas - inyectaremos esto en cada endpoint
# Usaremos un decorador o verificación manual

# ============================================================
# RUTAS PRINCIPALES
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    # Verificar autenticación
    if not get_authenticated_username(request):
        return RedirectResponse(url="/login", status_code=302)
    
    projects = db_get_projects()
    return templates.TemplateResponse(
        request=request,
        name="projects_list.html",
        context={"projects": projects}
    )

# ... (resto de las rutas seguirían aquí, pero las mantengo tal cual del original)
# Para no duplicar todo el archivo, voy a agregar solo la autenticación necesaria

# CRUD Proyectos - ejemplo con autenticación
@app.post("/projects", response_class=HTMLResponse)
async def create_project(request: Request, name: str = Form(...), description: str = Form(...), user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    project_id = str(uuid.uuid4())[:8]
    new_project = db_create_project(project_id, name, description)
    
    return templates.TemplateResponse(
        request=request,
        name="partials/project_card.html",
        context={"project": new_project}
    )

@app.delete("/projects/{project_id}", response_class=HTMLResponse)
async def delete_project(project_id: str, user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    if not db_delete_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return HTMLResponse(content="")

@app.put("/projects/{project_id}", response_class=HTMLResponse)
async def update_project(request: Request, project_id: str, name: str = Form(...), description: str = Form(...), user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    if not db_update_project(project_id, name, description):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    project = db_get_project(project_id)
    return templates.TemplateResponse(
        request=request,
        name="partials/project_card.html",
        context={"project": project}
    )

@app.get("/projects/{project_id}/edit", response_class=HTMLResponse)
async def edit_project_form(request: Request, project_id: str, user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    project = db_get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return templates.TemplateResponse(
        request=request,
        name="partials/project_edit_form.html",
        context={"project": project}
    )

# CRUD Tareas por proyecto
@app.post("/projects/{project_id}/tasks", response_class=HTMLResponse)
async def create_task(request: Request, project_id: str, title: str = Form(...), description: str = Form(...), status: str = Form("backlog"), user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    if not db_get_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    task_id = get_next_task_id()
    new_task = db_create_task(project_id, task_id, title, description, status)
    
    return templates.TemplateResponse(
        request=request,
        name="partials/task_card.html",
        context={"task": new_task, "project_id": project_id}
    )

@app.get("/projects/{project_id}/tasks/{task_id}/edit", response_class=HTMLResponse)
async def edit_task_form(request: Request, project_id: str, task_id: str, user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    if not db_get_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    task = db_get_task(project_id, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return templates.TemplateResponse(
        request=request,
        name="partials/task_edit_form.html",
        context={"task": task, "project_id": project_id}
    )

@app.get("/projects/{project_id}/view", response_class=HTMLResponse)
async def view_project_card(request: Request, project_id: str, user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    project = db_get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    # Obtener tareas para el contador
    project_with_tasks = db_get_project_with_tasks(project_id)
    
    return templates.TemplateResponse(
        request=request,
        name="partials/project_card.html",
        context={"project": project_with_tasks}
    )

@app.put("/projects/{project_id}/tasks/{task_id}/move", response_class=HTMLResponse)
async def move_task(request: Request, project_id: str, task_id: str, status: str = Form(...), user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    if not db_get_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    if not db_get_task(project_id, task_id):
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    if not db_move_task(project_id, task_id, status):
        raise HTTPException(status_code=404, detail="Error al mover tarea")
    
    return HTMLResponse(content=f'<span class="text-xs text-green-600 font-semibold">Movido a {COLUMNS.get(status, status)}</span>')

@app.put("/projects/{project_id}/tasks/{task_id}", response_class=HTMLResponse)
async def update_task(request: Request, project_id: str, task_id: str, title: str = Form(...), description: str = Form(...), user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    
    if not db_get_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    if not db_get_task(project_id, task_id):
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    if not db_update_task(project_id, task_id, title, description):
        raise HTTPException(status_code=500, detail="Error al actualizar tarea")
    
    task = db_get_task(project_id, task_id)
    return templates.TemplateResponse(
        request=request,
        name="partials/task_card.html",
        context={"task": task, "project_id": project_id}
    )

@app.delete("/projects/{project_id}/tasks/{task_id}", response_class=HTMLResponse)
async def delete_task(project_id: str, task_id: str, user: str = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="No autenticado")
    
    if not db_get_project(project_id):
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    if not db_delete_task(project_id, task_id):
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return HTMLResponse(content="")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)