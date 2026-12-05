# Tornazul Pinturas

Proyecto Django + TypeScript + MySQL (SENA – ADSO).

## Requisitos

| Herramienta | Versión | Para qué |
|---|---|---|
| Python | 3.12 o superior | Backend Django |
| Node.js | 20 o superior | Compilar TypeScript |
| XAMPP | 8.2 (trae MariaDB 10.4 y phpMyAdmin) | Base de datos. También sirve MySQL 8 |

## Instalación (una sola vez)

Todo se ejecuta dentro de la carpeta `tornazul/` (donde está `manage.py`).

```powershell
cd tornazul

# 1. Entorno virtual de Python
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Dependencias de Python (un comando)
pip install -r requirements.txt

# 3. Dependencias de TypeScript (un comando) y compilación
npm install
npm run build
```

## Base de datos

> **XAMPP:** en el Control Panel el botón **MySQL** arranca MariaDB. Si el puerto 80 está
> ocupado (IIS en Windows), cambie `Listen 80` por `Listen 8080` en
> `C:\xampp\apache\conf\httpd.conf`. phpMyAdmin queda en http://localhost:8080/phpmyadmin.
>
> **No use `DROP DATABASE`** en la MariaDB 10.4 de XAMPP en Windows: tumba el servidor.
> Para limpiar, borre las tablas una por una.

1. Cree la base de datos (phpMyAdmin → pestaña SQL, o consola `C:\xampp\mysql\bin\mysql.exe -u root`):

   ```sql
   CREATE DATABASE tornazul CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci;
   ```

2. Copie `.env.example` como `.env` y ponga el usuario y la contraseña de **su** MySQL.
   El archivo `.env` no se sube a git.

3. Cree las tablas:

   ```powershell
   python manage.py migrate
   ```

   Si las tablas `Proveedor` y `Producto` ya existían (creadas a mano en phpMyAdmin), use
   `python manage.py migrate --fake-initial`.

4. Cree un usuario para entrar:

   ```powershell
   python manage.py createsuperuser
   ```

## Ejecutar

```powershell
python manage.py runserver
```

Abra http://127.0.0.1:8000/user/login. Mientras modifica TypeScript deje corriendo `npm run watch`.

## Pruebas

```powershell
python manage.py test catalogo clientes ventas usuarios tornazul --keepdb
```

`--keepdb` evita que Django borre la base de pruebas al terminar (ver el aviso sobre `DROP DATABASE`).

Sin MySQL: ponga `DB_ENGINE=sqlite` en el `.env`.

## Arquitectura por capas

Cada módulo es una app de Django y se organiza así (ejemplo `catalogo/`):

| Capa | Archivo | Responsabilidad |
|---|---|---|
| Presentación | `views.py`, `urls.py`, `templates/`, `forms.py` | Recibir la petición, validar el formato, mostrar mensajes |
| Negocio | `services.py` | Reglas: nombres únicos, no eliminar registros en uso, normalizar datos |
| Acceso a datos | `repositories.py` | Único lugar que consulta el ORM |
| Datos | `models.py`, `migrations/` | Tablas y relaciones |

`core/` contiene las clases base (`BaseRepository`, `CrudService`, vistas CRUD genéricas y excepciones). Los otros módulos (clientes, ventas…) pueden heredarlas.

El frontend está en `frontend/src/*.ts` y se compila a `tornazul/public/js/dist/`.

## Módulo Catálogos (categorías y países)

| URL | Función |
|---|---|
| `/catalogo/categorias/` | Listar, buscar, crear, editar, activar/inactivar y eliminar categorías |
| `/catalogo/paises/` | Lo mismo para países |
| `/catalogo/api/categorias/` | JSON con categorías activas para llenar `<select>` |
| `/catalogo/api/paises/` | JSON con países activos |
| `/catalogo/api/<entidad>/<id>/dependencias/` | Indica si un registro se puede eliminar |

**Restricciones al eliminar:** `producto.categoria` y `Proveedor.pais` usan `on_delete=PROTECT`.
Si una categoría tiene productos o un país tiene proveedores, el sistema no la elimina, muestra un
mensaje con la cantidad de registros asociados y sugiere inactivarla.

**Usar los datos en el formulario de otro módulo:**

```html
<select name="categoria" class="form-select"
        data-opciones-url="{% url 'catalogo:api_categorias' %}"
        data-valor="{{ producto.categoria_id|default:'' }}" required></select>
```

O en un formulario de Django: `categoria = CategoriaChoiceField()` (de `catalogo.forms`).

## Módulos operativos

| URL | Función |
|---|---|
| `/clientes/` | Consultar, buscar, registrar, editar y eliminar clientes sin ventas asociadas |
| `/ventas/` | Consultar ventas y registrar una operación con cliente, producto y cantidad |
| `/ventas/nueva/` | Registrar una venta; el sistema guarda el detalle y descuenta existencias en una transacción |
| `/proveedor/mostrar` | Administrar proveedores |
| `/producto/mostrar` | Administrar productos, incluyendo la carga obligatoria de imagen |
| `/servicios/` | Crear, editar y eliminar servicios con imagen; los activos se muestran en el inicio |
| `/usuarios/` | Gestionar cuentas (acceso limitado a usuarios con permiso de personal) |

Las imágenes nuevas se almacenan en `media/productos/` y `media/servicios/`; con `DEBUG=True`,
Django las sirve localmente desde `/media/`. Las imágenes antiguas que estaban en
`public/img/` siguen resolviéndose desde los archivos estáticos.

El panel `/panel/` y los módulos operativos requieren una cuenta con permiso de personal
(`is_staff`). Las cuentas que se registran desde el formulario público no obtienen ese permiso.
El panel ofrece accesos a proveedores, productos, catálogos, clientes, ventas y servicios;
el módulo de usuarios aparece para personal administrador.
El proceso de venta actual registra un producto por operación; el historial y los detalles
conservan el precio unitario aplicado y protegen los registros de productos vendidos.
