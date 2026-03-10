# 👥 Sistema de Gestión de Usuarios y Roles

API REST para gestión de usuarios con autenticación JWT y control de acceso por roles (Admin, Docente, Estudiante). Diseñado como base para plataformas educativas tipo LMS.

## 🚀 Tecnologías
- Python 3.10+
- Flask + Flask-SQLAlchemy
- MySQL
- JWT (Flask-JWT-Extended)
- Bcrypt para hashing de contraseñas

## 📋 Roles del sistema
| Rol | Permisos |
|---|---|
| **Admin** | CRUD completo de usuarios y roles |
| **Docente** | Ver perfil, gestionar sus cursos |
| **Estudiante** | Ver perfil y cursos matriculados |

## ⚙️ Instalación
```bash
pip install flask flask-sqlalchemy flask-bcrypt flask-jwt-extended pymysql
```

Configurar `.env`:
```
DATABASE_URL=mysql+pymysql://root:password@localhost/user_management
JWT_SECRET=tu_clave_secreta
```

## 🔌 Endpoints
| Método | Ruta | Descripción | Rol requerido |
|---|---|---|---|
| POST | /auth/login | Iniciar sesión | Público |
| GET | /users | Listar usuarios | Admin |
| POST | /users | Crear usuario | Admin |
| PUT | /users/:id | Actualizar usuario | Admin / propio |
| DELETE | /users/:id | Desactivar usuario | Admin |
| GET | /roles | Listar roles | Autenticado |
| POST | /roles | Crear rol | Admin |
| GET | /profile | Ver perfil propio | Autenticado |

## 🧪 Ejemplo de uso
```bash
# Login
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@instituto.com", "password": "admin123"}'

# Crear usuario (con token)
curl -X POST http://localhost:5000/users \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Juan Pérez", "email": "juan@instituto.com", "password": "pass123", "role_id": 3}'
```
