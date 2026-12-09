# Sistema de Seguimiento de Órdenes de Producción

Proyecto web para llevar el control de órdenes de producción y registrar avances de fabricación, pensado para dejar de capturar estos datos a mano. Permite crear órdenes, reportar unidades producidas, ver el porcentaje de avance y revisar el historial de cada orden.

## Tecnologías usadas

- **Backend:** Python 3, Django y Django REST Framework
- **Base de datos:** PostgreSQL
- **Frontend:** React (con Vite)
- **Control de versiones:** Git y GitHub

## Estructura del proyecto

El repositorio está dividido en dos carpetas principales:

- `backend/`: contiene el proyecto de Django (`config/`) y la app `produccion/`, donde están los modelos, validaciones, endpoints de la API, el comando para cargar datos de prueba y los tests.
- `frontend/`: aplicación en React creada con Vite. Dentro de `src/` están los componentes (`OrdenForm` y `OrdenDetalle`) y el archivo `services/api.js` para conectarse con la API.

## Requisitos

- Python 3.10 o superior
- Node.js 18 o superior
- PostgreSQL corriendo en local

## Cómo instalarlo y correrlo

### 1. Clonar el proyecto

```bash
git clone [https://github.com/luisdolph/ordenes_produccion.git](https://github.com/luisdolph/ordenes_produccion.git)
cd ordenes_produccion
```

### 2. Crear la base de datos

En PostgreSQL (desde DBeaver, pgAdmin o consola) crea una base de datos vacía llamada `produccion_db`:

```sql
CREATE DATABASE produccion_db;
```

### 3. Levantar el Backend

Entra a la carpeta `backend`, crea y activa el entorno virtual:

```bash
cd backend
python -m venv venv
```

- En Windows (CMD): `venv\Scripts\activate`
- En Windows (PowerShell): `.\venv\Scripts\Activate.ps1`
- En Linux / Mac: `source venv/bin/activate`

Instala las dependencias:

```bash
pip install -r requirements.txt
```

Crea un archivo `.env` dentro de `backend/` (te puedes guiar con `.env.example`) y coloca tus datos locales de PostgreSQL:

```env
SECRET_KEY=django-insecure-clave-local-dev
DEBUG=True
DB_NAME=produccion_db
DB_USER=postgres
DB_PASSWORD=tu_password
DB_HOST=localhost
DB_PORT=5432
```

Corre las migraciones, carga los datos de prueba y enciende el servidor:

```bash
python manage.py migrate
python manage.py cargar_datos_prueba
python manage.py runserver
```

La API queda corriendo en `http://127.0.0.1:8000/api/`.

### 4. Levantar el Frontend

En otra terminal, desde la raíz del proyecto:

```bash
cd frontend
npm install
npm run dev
```

Con eso la aplicación abre en `http://localhost:5173`. Si necesitas cambiar la URL del backend, puedes definir `VITE_API_URL` en un archivo `frontend/.env`.

## Pruebas automatizadas

En `backend/produccion/tests.py` incluí 6 pruebas para validar que las reglas de negocio funcionen bien:

1. Que toda orden nueva empiece en estado `pendiente` y con `0` unidades producidas.
2. Que al registrar avances válidos se actualice el acumulado y el estado cambie solo (`pendiente` -> `en_proceso` -> `completada`).
3. Que se rechacen cantidades inválidas (`0`, negativos, decimales, texto, booleanos o nulos) sin modificar la orden ni su historial.
4. Que no permita pasarse de la cantidad planeada.
5. Que no deje registrar más avances cuando una orden ya está completada.
6. Que no permita repetir el mismo folio.

Para correrlas (dentro de `backend/` con el entorno virtual activo):

```bash
python manage.py test produccion -v 2
```

## Endpoints de la API

| Método | Ruta | Qué hace |
| :--- | :--- | :--- |
| `GET` | `/api/ordenes/` | Lista las órdenes (se puede filtrar con `?estado=pendiente`, `en_proceso` o `completada`) |
| `POST` | `/api/ordenes/` | Crea una orden nueva |
| `GET` | `/api/ordenes/{id}/` | Muestra el detalle de una orden con su historial de avances |
| `GET` | `/api/ordenes/{id}/avances/` | Devuelve el historial de avances de una orden |
| `POST` | `/api/ordenes/{id}/avances/` | Registra un nuevo avance validando las reglas de negocio |

## Preguntas de análisis

### 1. ¿Qué decisiones de arquitectura tomaste y por qué elegiste esa estructura?
Separé el proyecto en dos partes (`backend` y `frontend`) para mantener orden entre la lógica de negocio y la interfaz, además de que así la API queda lista por si después se quiere conectar desde otro lado, como una app móvil.

En Django preferí no meter toda la lógica dentro de las vistas; creé un archivo aparte (`services.py`) donde vive el registro de avances y el cambio automático de estados. Así esa misma función se usa tanto en la API como en el comando de datos de prueba. También puse los campos `cantidad_producida` y `estado` como solo lectura en el serializer y agregué validaciones directo en las tablas de PostgreSQL (`CheckConstraint`) para asegurar que los datos siempre cuadren.

### 2. ¿Cómo evitarías inconsistencias si dos operadores registran avances simultáneamente?
Si dos personas mandan un avance al mismo tiempo sobre la misma orden, ambos podrían leer el mismo saldo restante y terminar pasando la cantidad planeada.

Para evitar eso, en `services.py` envolví el registro en `transaction.atomic()` y bloqueé el registro de la orden usando `select_for_update()` en PostgreSQL. De esta forma, mientras se procesa el primer avance, el segundo espera unos milisegundos a que termine, lee el acumulado ya actualizado y valida contra lo que realmente falta. Si algo falla a la mitad, no se guarda nada.

### 3. ¿Cómo validarías que la solución satisface las necesidades reales de los operadores?
Lo primero sería hacer una prueba directa en planta durante uno o dos turnos en paralelo con el registro actual, para ver si los números cuadran y detectar dónde se traba la gente. También observaría cómo usan la pantalla en el dispositivo que realmente tienen en el área (tablet, PC o celular) para confirmar que el registro sea rápido, que los botones sean cómodos y que los mensajes de error se entiendan sin ayuda. Con los comentarios de operadores y supervisores ajustaría los detalles que solo salen en la operación diaria (por ejemplo, errores de captura).

### 4. ¿Qué mejorarías o priorizarías si contaras con más tiempo?
- Agregar inicio de sesión y roles (Operador y Supervisor) para saber quién registró cada avance y en qué turno.
- Agregar una forma de corregir errores de captura con un ajuste auditable y permiso de supervisor, sin borrar el historial original.
- Agregar una nomenclatura autocompletada, con consulta a la BD de la OP para que no quede tan abierto el nombre del folio unico. 
- Incluir buscador por folio o producto, paginación y exportación de reportes a Excel o CSV.
- Configurar Docker (`docker-compose`) para levantar PostgreSQL, backend y frontend con un solo comando, y agregar pruebas unitarias del lado de React.

### 5. ¿Cuál fue el principal reto técnico y cómo lo resolviste?
El principal reto fue mantener siempre cuadradas las órdenes con su historial de avances ante datos inválidos o peticiones simultáneas. Lo resolví centralizando la lógica en `services.py` con transacciones y bloqueo de fila en PostgreSQL, reforzando las validaciones en la API y verificando cada caso con pruebas automatizadas.

En lo personal fue un reto muy satisfactorio: aunque no dominaba al 100% el lenguaje ni el framework, me llevo un gran aprendizaje al poner en práctica todo el flujo con Git, el backend y el frontend, apoyándome también en herramientas de IA para investigar, resolver dudas y entender bien cada parte de la solución.