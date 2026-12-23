# Aula Posible

**Estrategias para que todos aprendan.**

Aula Posible es un banco de estrategias didácticas basadas en el Diseño Universal para el Aprendizaje (DUA), pensado para docentes de escuela común. Se usa desde el celular y la computadora.

Las estrategias se ordenan por la **barrera** que quitan en el aula, **nunca por discapacidad**. Las barreras están en el contexto (la consigna, los materiales, el espacio, la forma de evaluar), no en la persona.

Este repositorio tiene el **backend**: la API que guarda y entrega las barreras y las estrategias. Las pantallas llegan en una próxima etapa.

## Qué hace

- Muestra las barreras en 7 grupos, primero las del aula.
- Busca estrategias por barrera o por palabra, aunque se escriba sin tildes o con errores.
- Recibe posibles estrategias probadas en aulas para bajar barreras. La administradora revisa cada una antes de publicarla.
- Borra solas, a los 3 meses, las estrategias recibidas que no se publicaron.

## Qué no hace

- **Nunca guarda datos de alumnos.**
- No ordena nada por discapacidad.
- No usa inteligencia artificial en la versión 1.

## Con qué está hecha

- Python 3.12, FastAPI, Pydantic y SQLAlchemy.
- Alembic para los cambios en la base de datos.
- PostgreSQL en [Neon](https://neon.com) y la API publicada en [Render](https://render.com), los dos en su plan gratuito.
- SQLite para trabajar en la computadora.

## Seguridad

- Las claves viven en variables de entorno, nunca en el código ni en este repositorio.
- Contraseña de la administradora guardada con bcrypt y acceso con token (JWT) que vence.
- Límite de intentos en el login, en las propuestas y en los enlaces de baja.
- Los emails solo los ve la administradora y nunca quedan en los registros.
- Repositorio con verificación en dos pasos, protección contra claves (push protection) y avisos de Dependabot.

El detalle de las medidas y las pruebas está en la carpeta `docs/`.

## Cómo probarla en tu computadora

1. Crear y activar el entorno virtual:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Instalar las librerías:
   ```
   pip install -r requirements.txt
   ```
3. Crear un archivo `.env` con una clave secreta propia (mínimo 32 caracteres). Se puede generar con:
   ```
   python3 -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
   y escribirla así en `.env`:
   ```
   CLAVE_SECRETA=la-clave-que-generaste
   ```
   Sin `URL_BASE_DE_DATOS`, la API usa SQLite (`aulaposible.db`).
4. Crear las tablas:
   ```
   alembic upgrade head
   ```
5. Cargar las barreras desde una planilla CSV propia (la planilla de Aula Posible no está en el repositorio):
   ```
   python cargar_barreras.py barreras.csv
   ```
6. Crear la cuenta de administradora:
   ```
   python crear_administradora.py
   ```
7. Arrancar la API:
   ```
   uvicorn main:app --reload
   ```
   y abrir http://127.0.0.1:8000/docs para ver y probar cada ruta.

## Documentación

En la carpeta `docs/`: justificación, registro de decisiones, seguridad y pruebas, y requisitos (SRS).

## Autora

Lucrecia Yolanda Yuzek, docente de educación especial, diplomada en IA y desarrolladora full stack.

Diseñó Aula Posible y programó ella misma este backend:

- **Programación:** Python, FastAPI, Pydantic y SQLAlchemy.
- **Bases de datos:** SQLite, PostgreSQL y migraciones con Alembic.
- **Publicación:** Git y GitHub, Render y Neon.
- **Seguridad:** contraseñas con bcrypt, tokens JWT, límite de intentos, cuidado de datos personales (Ley 25.326) y revisiones de seguridad antes de cada publicación.
- **Requisitos y documentación:** SRS, registro de decisiones y plan de pruebas.
- **Inteligencia artificial:** Diplomatura en IA y Automatizaciones (UTN) y formación en Orquestadores de IA (Silicon Misiones). Desarrolló este proyecto con la asistencia de Claude (Anthropic) como herramienta de trabajo.

El contenido de las estrategias no forma parte de este repositorio.
