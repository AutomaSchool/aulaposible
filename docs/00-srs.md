# SRS de Aula Posible – Versión 1

21 de diciembre de 2026 · Lucrecia Yolanda Yuzek

*Especificación de requisitos de software. Armada con Lu, sección por sección, el 21 de diciembre de 2026. Lo marcado **\[a definir con Lu\]** todavía no está decidido.*

## 1. Introducción

### 1.1 Propósito

Este documento define qué se construye en la versión 1 de Aula Posible. Es la versión más chica que funciona de punta a punta: una docente entra, elige una barrera y encuentra estrategias. Otra docente puede proponer una estrategia, y la administradora la revisa antes de publicarla.

### 1.2 Alcance

Aula Posible es un banco de estrategias didácticas basadas en el DUA para docentes de escuela común. Las estrategias se ordenan por la **barrera** que quitan en el aula, nunca por la discapacidad del alumno. Se usa desde el celular y la computadora. Es un proyecto real y propio.

La versión 1 es **solo el backend** (la API) y **no usa IA**.

En la versión 1 SÍ entra:

- Ver las 59 barreras, en 7 grupos.
- Buscar estrategias por barrera o por palabra (sin importar tildes, mayúsculas ni errores de ortografía).
- Enviar una propuesta de estrategia, sin crear cuenta.
- Que la administradora revise, edite y publique las propuestas.
- Una lista de contactos opcional, solo con quienes lo acepten.

Fuera de alcance (para después): pantallas (frontend), cuadernillos de lectoescritura (idea: enviarlos a quien deje su contacto), botón «Descargar PDF», «Compartir por WhatsApp», «La probé en mi aula», diagnósticos como puerta de entrada y cafecito.

Nunca entra: datos de alumnos.

### 1.3 Autora

Lucrecia Yolanda Yuzek, docente de educación especial, autora y administradora.

## 2. Usuarios y datos

### 2.1 Usuarios y roles

| Usuario | Puede hacer | No puede hacer |
| --- | --- | --- |
| Docente que consulta (sin cuenta) | Ver las 59 barreras, buscar y leer estrategias publicadas. | Ver propuestas pendientes, emails ni contactos. |
| Docente que aporta (sin cuenta) | Enviar una propuesta con su nombre, email e historia (hasta 100 palabras), aceptando las Condiciones de aporte. Elegir si quiere quedar en la lista de contactos. | Publicar, ni ver propuestas de otras colegas. |
| Administradora (Lu, única con contraseña) | Ver las propuestas pendientes con su email, editarlas y publicarlas. Ver la lista de contactos. | — |

### 2.2 Datos que se guardan

| Dato | Qué tiene | Se relaciona con |
| --- | --- | --- |
| Barrera | nombre, descripción, grupo (uno de los 7) | Estrategias, Palabras de búsqueda |
| Palabra de búsqueda | la palabra | una Barrera |
| Estrategia | título, principio DUA, si necesita recursos, fundamento, autora, estado (pendiente o publicado) | Barreras (de 1 a 5), Pasos, Fuentes, Propuesta |
| Paso | orden y texto | una Estrategia |
| Fuente | la cita | una Estrategia |
| Propuesta | email, historia, acepta condiciones, versión de las condiciones, fecha | una Estrategia |
| Contacto | nombre, email, fecha y versión del texto aceptado | ninguno (lista aparte) |

Relaciones: una estrategia puede servir a varias barreras, y una barrera tiene varias estrategias (muchos a muchos). Cada propuesta trae una sola estrategia.

Aviso en la historia: «Si contás algo sobre un alumno o alumna, usá solo un nombre de pila inventado y su edad entre paréntesis. Ejemplo: Tomi (8 años, nombre cambiado). No escribas apellidos, escuela ni datos reales.»

Seguridad: los emails solo los ve la administradora. Nunca se guardan datos de alumnos.

## 3. Requisitos no funcionales

| Código | Condición |
| --- | --- |
| RNF-01 | PostgreSQL en Neon (gratis) al publicar; SQLite mientras se desarrolla. |
| RNF-02 | Modelos con SQLAlchemy y cambios en la base con migraciones (Alembic). |
| RNF-03 | Dos niveles de permiso: público (consulta y propuestas) y administradora. |
| RNF-04 | Contraseña de la administradora guardada cifrada (bcrypt) y acceso con token (JWT). |
| RNF-05 | Límite de intentos en el inicio de sesión (5 intentos, bloqueo de 15 minutos), en propuestas y en enlaces de baja. |
| RNF-06 | Claves en variables de entorno, nunca en el código ni en GitHub. |
| RNF-07 | `ruff check .` sin errores. |
| RNF-08 | Registro de lo que pasa (logging) sin guardar emails ni historias. |
| RNF-09 | Todos los datos que entran se revisan con Pydantic (email válido, historia de hasta 100 palabras). |
| RNF-10 | Conexión segura (HTTPS) al publicar. |
| RNF-11 | La API se publica en Render (gratis), conectada a GitHub, con el dominio aulaposible.ar. Sin Docker por ahora. |
| RNF-12 | Una segunda base gratis en Neon, solo para pruebas contra PostgreSQL. |
| RNF-13 | Repositorio público en GitHub con 6 capas de seguridad: verificación en dos pasos, `.env` fuera del repo, protección contra claves (secret scanning), contenido de las fichas fuera del repo, avisos de Dependabot y /revision-seguridad antes de cada subida. |
| RNF-14 | Sin «despertador» por ahora: si la API se durmió, la primera visita espera cerca de 1 minuto. Cuando haya pantallas, mensaje amable, invitante y persuasivo durante la espera. Si crece el uso, pasar a Render pago (US$7 por mes). |

## 4. Requisitos funcionales

Para todas las docentes (sin cuenta):

| Código | El sistema debe permitir… |
| --- | --- |
| RF-01 | Ver las 59 barreras en 7 grupos, primero las del aula. Las repetidas muestran «ver también». |
| RF-02 | Ver las estrategias publicadas de una barrera. |
| RF-03 | Buscar estrategias por palabra, sin importar tildes, mayúsculas ni errores de ortografía. |
| RF-04 | Leer una ficha completa: barrera, título, pasos, con o sin recursos, principio DUA, autora, fundamento y fuentes. |
| RF-05 | Enviar una propuesta: la estrategia, su nombre, email, historia (con el aviso sobre alumnos) y la aceptación de las Condiciones. Queda «pendiente». Incluye un campo trampa invisible contra bots. |
| RF-06 | Marcar, si quiere, una casilla aparte y sin marcar de entrada: «Quiero seguir sumando ideas para que todos aprendan. Avisame cuando haya nuevas estrategias, encuentros o capacitaciones de soyautoma.com». Debajo: «Podés darte de baja cuando quieras, con un clic». |

Solo para la administradora:

| Código | El sistema debe permitir… |
| --- | --- |
| RF-07 | Iniciar sesión con contraseña. El usuario se crea una sola vez con un script, sin formulario de registro. |
| RF-08 | Ver las propuestas pendientes, con el email de cada colega. |
| RF-09 | Editar una propuesta antes de publicarla. |
| RF-10 | Publicar una propuesta. Al publicarla, se borra el email de la propuesta. |

Automático y contactos:

| Código | El sistema debe… |
| --- | --- |
| RF-11 | Borrar, a los 3 meses, toda propuesta no publicada con todos sus datos. Se hace «al despertar»: cuando la API arranca y cuando entra la administradora. |
| RF-12 | Permitir darse de baja de la lista de contactos con un clic desde el email y una confirmación (botón «Confirmar baja»), con un enlace único para cada contacto. La confirmación evita bajas por accidente cuando el correo revisa los enlaces solo (decidido por Lu el 22-dic). |
| RF-13 | Permitir que la administradora borre una estrategia, publicada o pendiente, con sus pasos, fuentes y propuesta. Se borra para siempre: no hay papelera. Sirve para corregir una estrategia publicada por error (decidido por Lu el 23-dic). |

Cada email que se envíe a la lista lleva el enlace de baja y el texto legal que pide la Ley 25.326 (art. 27) y la Disposición 4/2009. La base de contactos se inscribe en la AAIP.

## 5. Restricciones

Permitido:

- Usar las librerías elegidas (FastAPI, Pydantic, SQLAlchemy), y otras solo si se justifican.
- Usar servicios gratis (Render y Neon). Cualquier gasto lo decide Lu antes.
- Sumar en la versión 2 lo que quedó para después.

No permitido:

- Guardar datos de alumnos.
- Ordenar las estrategias por discapacidad: siempre por barrera.
- Copiar textos o números de CAST, o poner enlaces a CAST en las fichas.
- Usar imágenes ajenas.
- Publicar una propuesta sin revisión de la administradora.
- Usar un email para algo que la colega no aceptó.
- Subir claves o contraseñas a GitHub.
- Usar IA en la versión 1.
- Apuntar activamente a España. Las docentes de España pueden usarla, pero enviarles ofertas de capacitación podría hacer aplicar el RGPD.

## 6. Cronograma

Sin fechas, porque no hay apuro. El orden sí importa:

1. Migraciones de la base con Alembic.
2. Rutas públicas: barreras, búsqueda, ficha y propuesta.
3. Inicio de sesión de la administradora y sus rutas.
4. Lista de contactos y baja con un clic.
5. Borrado automático a los 3 meses.
6. Cargar las 59 barreras y las primeras estrategias.
7. Subir el código a GitHub y publicar en Render + Neon, con aulaposible.ar.

## 7. Criterios de aceptación

La versión 1 está terminada si:

1. Cumple todos los RNF (01 a 14) y los RF (01 a 13).
2. Pasan todas las pruebas de la sección 9 (P-01 a P-42).
3. Se clona en otra compu siguiendo el README y funciona.
4. La revisión de seguridad (/revision-seguridad) no encuentra problemas graves.
5. Funciona en aulaposible.ar con conexión segura (HTTPS).

## 8. Recomendaciones

- Terminar la base y las migraciones antes de las rutas: si la base cambia después, se repite trabajo.
- No dejar el inicio de sesión para el final: es la parte con más piezas.
- Contar las 100 palabras de la historia en el servidor, no solo en el formulario.
- Nunca escribir emails en los registros (logs).
- Probar contra la base de pruebas antes de cada publicación.

## 9. Plan de pruebas

Regla de oro: si una sola prueba falla, no se publica. Las pruebas A a G se escriben con pytest (Lu lo aprende cuando llegue el momento). Las de búsqueda con errores de ortografía se corren en la base de pruebas de Neon.

A. Consulta

- P-01 Pedir las barreras → llegan las 59, en 7 grupos, primero las del aula.
- P-02 Una barrera repetida → aparece una sola vez, con «ver también».
- P-03 Pedir estrategias de una barrera → solo aparecen las publicadas.
- P-04 Pedir una barrera que no existe → error claro, sin que se caiga nada.
- P-05 Buscar una palabra → la encuentra aunque tenga tildes, mayúsculas o errores. Sin resultados → lista vacía. Búsqueda vacía → error claro.
- P-06 Buscar algo que solo está en una pendiente → no aparece.
- P-07 Abrir una ficha → trae todos sus datos y nunca el email.

B. Propuestas

- P-08 Propuesta completa → se guarda como «pendiente», con la fecha puesta por el sistema.
- P-09 Historia de 100 palabras → se acepta. De 101 → se rechaza.
- P-10 Email mal escrito → se rechaza.
- P-11 Sin aceptar las Condiciones → se rechaza.
- P-12 Con 0 barreras, con más de 5, o con una que no existe → se rechaza.
- P-13 Campos vacíos o solo con espacios → se rechazan.
- P-14 Alguien intenta mandarla ya como «publicado» → se guarda igual como pendiente.
- P-15 La respuesta después de enviar no muestra el email.
- P-16 Textos con código o comandos escondidos → se guardan como texto común, no hacen nada.
- P-17 Casilla sin marcar → no se crea contacto. Marcada → se crea, con fecha y versión del texto.

C. Administradora

- P-18 Contraseña correcta → entra. Incorrecta → mensaje general, sin decir qué estuvo mal.
- P-19 Cinco intentos fallidos seguidos → se bloquea 15 minutos.
- P-20 Entrar a las rutas de administradora sin permiso, con permiso vencido o falsificado → se rechaza siempre.
- P-21 Ver pendientes → aparecen con su email, solo para la administradora.
- P-22 Editar una pendiente → se guarda, con los mismos controles de P-09 a P-13.
- P-23 Publicar → aparece para todas, y el email de la propuesta se borra.
- P-24 Publicar algo ya publicado o que no existe → error claro.
- P-25 Mirar la base por dentro → la contraseña está cifrada, nunca legible.

D. Borrado de los 3 meses

- P-26 Pendiente de 91 días → se borra al arrancar y al entrar la administradora. De 89 días → sigue. Publicada vieja → sigue. Los contactos no se tocan.

E. Contactos

- P-27 Enlace de baja → borra ese contacto. Enlace inventado → no borra a nadie. Darse de baja dos veces → mensaje amable.

F. Límites contra spam y bots

- P-28 Muchas propuestas seguidas desde el mismo lugar → se frenan.
- P-39 Mil propuestas en un minuto → solo pasan 5 por hora desde un mismo lugar; las demás se frenan y la base no se llena.
- P-40 Campo trampa completado → se descarta sin guardar nada.
- P-41 Mil intentos de entrar a la cuenta → se bloquea a los 5, aunque después pongan la contraseña correcta.
- P-42 Mil enlaces de baja inventados → no se borra a nadie y se frenan.

G. Seguridad y calidad, antes de publicar

- P-29 `ruff check .` sin errores.
- P-30 Revisar los registros después de una propuesta → no hay emails ni historias.
- P-31 El repo no tiene `.env` ni claves, tampoco en cambios viejos.
- P-32 /revision-seguridad sin problemas graves.
- P-33 Dependabot sin alertas graves.
- P-34 Todo pasa en SQLite y en la base de pruebas de Neon.
- P-35 Clonar en una carpeta nueva y seguir el README → funciona.

H. A mano, ya publicado en aulaposible.ar

- P-36 Entrar con http → pasa solo a https.
- P-37 Primera visita después de 15 minutos sin uso → tarda cerca de 1 minuto (normal, sin despertador); la siguiente es rápida.
- P-38 Mandar una propuesta de prueba, publicarla, verla desde el celular y después borrarla.

## Pendiente \[a definir con Lu\]

- Cómo se muestra soyautoma.com lo más visible posible (pantallas, versión 2). Los emails van firmados por Aula Posible, con una invitación a conocer soyautoma.com.
