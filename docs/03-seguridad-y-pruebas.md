# Aula Posible: seguridad y pruebas

*Documento 3 de 4. Versión 1.0 (aprobada por Lu), 21 de diciembre de 2026. Va al repositorio público, carpeta docs.*

**Regla de oro: si una sola prueba falla, no se publica.**

Este documento junta todo lo que cuida a Aula Posible: qué protege, cómo, y cómo se comprueba. Sale del SRS (secciones 3 y 9). La columna **Resultado** se completa cuando se corra cada prueba.

## 1. Qué se protege

| Qué | Por qué importa |
|---|---|
| Emails y nombres de las colegas | Son datos personales (Ley 25.326). Solo los ve la administradora. |
| La cuenta de la administradora | Quien entra puede publicar y ver emails. |
| Las claves de la base y del sistema | Con ellas se entra a todos los datos. |
| El contenido de las fichas | Es el trabajo de Lu y de las colegas. |
| Los alumnos | Nunca se guardan sus datos. |

## 2. Medidas de seguridad del sistema

| Código | Medida | Para qué |
|---|---|---|
| RNF-03 | Dos niveles de permiso: público y administradora | Que nadie más vea propuestas pendientes ni emails. |
| RNF-04 | Contraseña cifrada (bcrypt) y acceso con token (JWT) | Si alguien ve la base, no puede leer la contraseña. |
| RNF-05 | Límite de intentos: inicio de sesión (5 intentos, bloqueo de 15 min), propuestas (5 por hora desde un mismo lugar) y enlaces de baja | Frenar a quien prueba contraseñas o manda basura. |
| RNF-06 | Claves en variables de entorno (`.env`), nunca en el código | Que no se filtren al subir el código. |
| RNF-08 | Registros (logs) sin emails ni historias | Que los datos personales no queden copiados donde no deben. |
| RNF-09 | Todo lo que entra se revisa con Pydantic | Rechazar datos mal formados o peligrosos. |
| RNF-10 | Conexión segura (HTTPS) | Que nadie lea los datos en el camino. |
| RF-05 | Campo trampa invisible en el formulario | Descartar envíos de bots. |
| RF-10 | El email de la propuesta se borra al publicarla | Guardar datos solo mientras hacen falta. |
| RF-11 | Borrado automático a los 3 meses de lo no publicado | Ídem, por Ley 25.326. |

## 3. Las 6 capas del repositorio público de GitHub

Que el código se vea no es el peligro. El peligro es publicar claves.

| Capa | Qué hace |
|---|---|
| 1. Verificación en dos pasos en GitHub | Aunque roben la contraseña, no pueden entrar. |
| 2. `.env` fuera del repo | Las claves nunca se suben (está en `.gitignore`). En Render se cargan aparte. |
| 3. Protección contra claves (secret scanning) | GitHub frena la subida si detecta una clave. |
| 4. Contenido de las fichas fuera del repo | Vive en la base de datos: el código se ve, las estrategias no se copian desde GitHub. La planilla de barreras (`barreras.csv`) también queda fuera (está en `.gitignore`). |
| 5. Avisos de Dependabot | Avisa si una librería usada tiene un problema de seguridad. |
| 6. /revision-seguridad antes de cada subida | Revisión estricta del código antes de publicarlo. |

## 4. Plan de pruebas (P-01 a P-42)

Las pruebas A a G se escriben con pytest. Las de búsqueda con errores de ortografía se corren en la base de pruebas de Neon.

### A. Consulta

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-01 | Pedir las barreras → llegan las 59, en 7 grupos, primero las del aula. | Pendiente |
| P-02 | Una barrera repetida → aparece una sola vez, con «ver también». | Pendiente |
| P-03 | Pedir estrategias de una barrera → solo aparecen las publicadas. | Pendiente |
| P-04 | Pedir una barrera que no existe → error claro, sin que se caiga nada. | Pendiente |
| P-05 | Buscar una palabra → la encuentra aunque tenga tildes, mayúsculas o errores. Sin resultados → lista vacía. Búsqueda vacía → error claro. | Pendiente |
| P-06 | Buscar algo que solo está en una pendiente → no aparece. | Pendiente |
| P-07 | Abrir una ficha → trae todos sus datos y nunca el email. | Pendiente |

### B. Propuestas

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-08 | Propuesta completa → se guarda como «pendiente», con la fecha puesta por el sistema. | Pendiente |
| P-09 | Historia de 100 palabras → se acepta. De 101 → se rechaza. | Pendiente |
| P-10 | Email mal escrito → se rechaza. | Pendiente |
| P-11 | Sin aceptar las Condiciones → se rechaza. | Pendiente |
| P-12 | Con 0 barreras, con más de 5, o con una que no existe → se rechaza. | Pendiente |
| P-13 | Campos vacíos o solo con espacios → se rechazan. | Pendiente |
| P-14 | Alguien intenta mandarla ya como «publicado» → se guarda igual como pendiente. | Pendiente |
| P-15 | La respuesta después de enviar no muestra el email. | Pendiente |
| P-16 | Textos con código o comandos escondidos → se guardan como texto común, no hacen nada. | Pendiente |
| P-17 | Casilla sin marcar → no se crea contacto. Marcada → se crea, con fecha y versión del texto. | Pendiente |

### C. Administradora

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-18 | Contraseña correcta → entra. Incorrecta → mensaje general, sin decir qué estuvo mal. | Pendiente |
| P-19 | Cinco intentos fallidos seguidos → se bloquea 15 minutos. | Pendiente |
| P-20 | Entrar a las rutas de administradora sin permiso, con permiso vencido o falsificado → se rechaza siempre. | Pendiente |
| P-21 | Ver pendientes → aparecen con su email, solo para la administradora. | Pendiente |
| P-22 | Editar una pendiente → se guarda, con los mismos controles de P-09 a P-13. | Pendiente |
| P-23 | Publicar → aparece para todas, y el email de la propuesta se borra. | Pendiente |
| P-24 | Publicar algo ya publicado o que no existe → error claro. | Pendiente |
| P-25 | Mirar la base por dentro → la contraseña está cifrada, nunca legible. | Pendiente |

### D. Borrado de los 3 meses

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-26 | Pendiente de 91 días → se borra al arrancar y al entrar la administradora. De 89 días → sigue. Publicada vieja → sigue. Los contactos no se tocan. | Pendiente |

### E. Contactos

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-27 | Enlace de baja → borra ese contacto. Enlace inventado → no borra a nadie. Darse de baja dos veces → mensaje amable. | Pendiente |

### F. Límites contra spam y bots

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-28 | Muchas propuestas seguidas desde el mismo lugar → se frenan. | Pendiente |
| P-39 | Mil propuestas en un minuto → solo pasan 5 por hora desde un mismo lugar; la base no se llena. | Pasó (23-dic-2026, versión publicada): 6 envíos seguidos, cada uno con una dirección inventada distinta en X-Forwarded-For → 5 pasaron a revisión (422, vacíos, no se guardó nada) y el 6.º quedó frenado (429). La portera reconoce a cada visitante por la etiqueta CF-Connecting-IP, que pone Cloudflare y que no se puede inventar (ver abajo). |
| P-40 | Campo trampa completado → se descarta sin guardar nada. | Pendiente |
| P-41 | Mil intentos de entrar a la cuenta → se bloquea a los 5, aunque después pongan la contraseña correcta. | Pendiente |
| P-42 | Mil enlaces de baja inventados → no se borra a nadie y se frenan. | Pasó (23-dic-2026, versión publicada): 21 intentos con un enlace falso → 20 respuestas iguales (200, no revela nada ni borra a nadie) y el 21.º frenado (429). |

### G. Seguridad y calidad, antes de publicar

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-29 | `ruff check .` sin errores. | Pendiente |
| P-30 | Revisar los registros después de una propuesta → no hay emails ni historias. | Pasó (23-dic-2026): en el registro de Render, la búsqueda «@» no encontró emails, después de varias propuestas de prueba. |
| P-31 | El repo no tiene `.env` ni claves, tampoco en cambios viejos. Cómo se revisa: `git log --all --name-only --format="" \| sort -u` lista todos los archivos que Git guardó alguna vez, en toda la historia. No deben aparecer `.env`, la base de datos (`.db`), `.venv` ni la planilla `barreras.csv`. Se hace antes de que el repo sea público, porque la historia también se publica. | Pasó (22-dic-2026) |
| P-32 | /revision-seguridad sin problemas graves. | Pasó (22-dic-2026): 0 críticos, 0 altos |
| P-33 | Dependabot sin alertas graves. | Pasó (23-dic-2026): 0 alertas abiertas, 0 cerradas. Malware alerts también activado. |
| P-34 | Todo pasa en SQLite y en la base de pruebas de Neon. | Parcial (23-dic-2026): pasó en SQLite y en un PostgreSQL 16 de prueba (migraciones, barreras, propuesta, edición, publicación, búsqueda, baja y borrado de 3 meses). En Neon pasaron: migraciones, carga de las 59 barreras, cuenta de la administradora, login, propuesta oculta, panel, publicar, ver por barrera, buscar y borrar la estrategia. Falta en Neon: la baja con un enlace real (cuando existan los emails). |
| P-35 | Clonar en una carpeta nueva y seguir el README → funciona. | Pendiente |

### H. A mano, ya publicado en aulaposible.ar

| Prueba | Qué se hace → qué tiene que pasar | Resultado |
|---|---|---|
| P-36 | Entrar con http → pasa solo a https. | Pasó (23-dic-2026) en aulaposible.onrender.com: http responde 301 → https. Repetir cuando se conecte el dominio aulaposible.ar. |
| P-37 | Primera visita después de 15 minutos sin uso → tarda cerca de 1 minuto (normal, sin despertador); la siguiente es rápida. | Pasó (23-dic-2026): después de 15 minutos sin visitas, la primera tardó 20 segundos (menos de lo esperado) y la siguiente, 0,4 segundos. Ambas con 200. |
| P-38 | Mandar una propuesta de prueba, publicarla, verla desde el celular y después borrarla. | Pasó (22 y 23-dic-2026): propuesta enviada (201), oculta desde el celular ([]), visible solo en el panel; publicada (200), aparece en su barrera y en la búsqueda; borrada con la ruta nueva de la administradora (200) y ya no aparece ([]). Con un número de estrategia que no existe, responde 404 y no borra nada. |

## Si un token o una clave quedan a la vista

Estrategia anotada el 22-dic-2026, después de que un token de la administradora apareció en una captura de pantalla.

- **Qué es el riesgo:** el token abre el panel de la administradora hasta que vence (30 minutos), aunque nadie sepa la contraseña.
- **Qué se hace:** generar una `CLAVE_SECRETA` nueva y cambiarla en Render (Environment), lo que vuelve a publicar la API. Todos los tokens firmados con la clave anterior dejan de funcionar al instante.
- **Cómo se comprueba:** usar el token viejo en una ruta de la administradora → tiene que dar **401**.
- **Prevención:** antes de mandar una captura de Swagger, tapar la línea «Authorization: Bearer…». Lo mismo con la dirección de Neon: nunca se pega en un chat ni en un archivo; si se expone, se cambia la contraseña en Neon («Reset password») y en Render.
- Resultado 22-dic-2026: clave cambiada y token viejo comprobado con 401.

## Cómo reconoce la API a cada visitante (detrás de Render)

Estrategia medida y decidida el 23-dic-2026.

- **El problema:** en Render, todas las visitas pasan por intermediarios (Cloudflare y el sistema de Render). Si la portera mira la dirección de quien le entrega la visita, ve siempre la de un intermediario, o una que el visitante puede inventar.
- **Qué se midió:** con una ruta temporal, solo para la administradora y con las direcciones tapadas, se mandó una visita normal y otra con direcciones inventadas. Resultado: `X-Forwarded-For` y la dirección que ve el servidor **se dejaron engañar**; `CF-Connecting-IP` y `True-Client-IP` **mostraron la dirección real**. Además, Cloudflare **rechaza** (error 1000) cualquier visita que traiga `CF-Connecting-IP` inventada.
- **Decisión de Lu:** usar `CF-Connecting-IP`, la única con doble garantía (documentación de Cloudflare + prueba propia). Si la etiqueta no trae una dirección válida, se ignora. En la compu de desarrollo, sin Cloudflare, se usa la dirección de siempre.
- La ruta temporal de diagnóstico **se borró** después de la prueba (comprobado: 404).

## Si la base se duerme

Neon (plan gratis) se duerme a los 5 minutos sin uso y corta las conexiones. Eso causaba un error 500 en la primera visita después. Arreglo: la API prueba la conexión antes de usarla (`pool_pre_ping`) y, si hay un error, el registro no copia los datos de la consulta (`hide_parameters`, cuida RNF-08). Encontrado y arreglado el 22-dic-2026.

## 5. Registro de revisiones de seguridad

Cada vez que se corra /revision-seguridad, se anota acá la fecha y el resultado general.

| Fecha | Qué se revisó | Resultado general |
|---|---|---|
| 22-dic-2026 | Todo el código guardado en Git, antes de subirlo a GitHub | Sin problemas críticos ni altos. 3 medios que se resuelven al publicar en Render y Neon, y 5 bajos. |
| 23-dic-2026 | Seguimiento ya publicada | Los 3 medios, resueltos: registro de visitas apagado, conexión cifrada con Neon y límite de intentos que no se deja engañar. Además se encontró y arregló un error 500 cuando Neon se dormía. |

**Importante:** el detalle de un problema de seguridad encontrado se guarda **fuera del repo público** hasta que esté arreglado, para no darle pistas a nadie. Acá solo queda "se encontró y se arregló".
