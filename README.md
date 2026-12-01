# Luxury Cars – Concesionario y taller de autos de lujo

Evaluación Sumativa N°4 · Programación Back-End (TI3041) · INACAP Curicó

## 1. Instrucciones para instalar y ejecutar el sistema

Requisito: Python 3.10 o superior.

```bash
# 1. Crear y activar el entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / Mac

# 2. Instalar las dependencias
pip install -r requirements.txt

# 3. Crear las tablas de la base de datos
python manage.py migrate

# 4. Cargar los datos de prueba
python manage.py cargar_datos

# 5. Ejecutar el servidor
python manage.py runserver
```

Abrir en el navegador: http://127.0.0.1:8000/

---

## 2. Base de datos

El proyecto usa SQLite. El archivo `db.sqlite3` ya viene con los datos de prueba cargados.

Para generar las tablas y los datos desde cero:

```bash
python manage.py migrate
python manage.py cargar_datos --reiniciar
```

---

## 3. Usuarios de prueba

Contraseña de todos los usuarios: **`Luxury2026!`**

| Usuario     | Rol           |
|-------------|---------------|
| `admin`     | Administrador |
| `vendedor1` | Vendedor      |
| `vendedor2` | Vendedor      |
| `mecanico1` | Mecánico      |
| `mecanico2` | Mecánico      |

---

## 4. Endpoints de la API RESTful

Autenticación: Basic Auth (usuario y contraseña) o sesión iniciada en el navegador.
GET lo puede usar cualquier usuario autenticado; POST solo Administrador y Vendedor.
Las respuestas se entregan en formato JSON.

| Método | URL               | Descripción |
|--------|-------------------|-------------|
| GET    | `/api/vehiculos/` | Consulta los vehículos registrados. Filtros opcionales: `?estado=DISPONIBLE`, `?marca=porsche` |
| POST   | `/api/vehiculos/` | Registra un nuevo vehículo |
| GET    | `/api/clientes/`  | Consulta los clientes registrados. Búsqueda opcional: `?q=nombre` |
| POST   | `/api/clientes/`  | Registra un nuevo cliente |

Ejemplo POST `/api/vehiculos/`:
```json
{
  "marca": 4,
  "modelo": "911 GT3 RS",
  "anio": 2025,
  "vin": "WP0ZZZ99ZTS392001",
  "color": "Verde Python",
  "kilometraje": 0,
  "combustible": "BENCINA",
  "potencia_hp": 518,
  "precio": 320000000
}
```

Ejemplo POST `/api/clientes/`:
```json
{
  "rut": "22.222.222-2",
  "nombres": "Luis",
  "apellidos": "Paz Ramírez",
  "email": "luis.paz@correo.cl",
  "telefono": "+56922222222"
}
```

La API se puede probar con Postman importando `Luxury_Cars_API.postman_collection.json`,
o desde el navegador en la interfaz de Django REST Framework.

---

## 5. URL del sistema publicado

https://__________.pythonanywhere.com

---

## 6. Declaración de uso de inteligencia artificial

Para este proyecto usé una herramienta de inteligencia artificial como apoyo
para generar la estructura del proyecto, los modelos, las vistas, las plantillas, la API, los datos
de prueba y esta documentación. Revisé el código, lo probé y lo adapté a los requisitos de la
evaluación.