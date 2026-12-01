# Luxury Cars – Concesionario y taller de autos de lujo

Evaluación Sumativa N°4 · Programación Back-End (TI3041) · INACAP Curicó

---

## 1. Instrucciones para instalar y ejecutar el sistema

Requisito: Python 3.10 o superior.

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver
```

En Linux o Mac el entorno virtual se activa con `source venv/bin/activate`.

Abrir en el navegador: http://127.0.0.1:8000/

---

## 2. Base de datos

El proyecto usa SQLite. El archivo `db.sqlite3` ya viene con los datos de prueba.

Para crear las tablas y cargar los datos de prueba desde cero:

```bash
python manage.py migrate
python manage.py cargar_datos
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

La API requiere iniciar sesión (sesión del navegador o Basic Auth con usuario y contraseña).
Las respuestas se entregan en formato JSON.

| Método | URL               | Descripción |
|--------|-------------------|-------------|
| GET    | `/api/vehiculos/` | Consulta los vehículos registrados |
| POST   | `/api/vehiculos/` | Registra un nuevo vehículo |

Ejemplo de POST:
```json
{
  "marca": 3,
  "modelo": "911 GT3 RS",
  "anio": 2025,
  "color": "Verde",
  "kilometraje": 0,
  "precio": 320000000
}
```

`marca` corresponde al id de la marca. Los vehículos registrados por la API se ven en la página
de vehículos del sistema.

---

## 5. URL del sistema publicado

https://baastirt.pythonanywhere.com

---

## 6. Declaración de uso de inteligencia artificial

Para el desarrollo de este proyecto utilicé como herramienta de apoyo para
generar el código base del sistema, hacer el diseño de las páginas con Bootstrap y corregir
errores. Revisé y probé el funcionamiento del sistema antes de entregarlo.