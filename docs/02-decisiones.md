# Aula Posible: registro de decisiones

*Documento 2 de 4. Versión 1.0 (aprobada por Lu), 21 de diciembre de 2026. Va al repositorio público, carpeta docs.*

Acá queda anotada cada decisión importante: qué opciones se compararon, cuánto cuestan, qué eligió Lu y por qué. Los precios se revisaron el 21 de diciembre de 2026 y pueden cambiar: antes de pagar algo, se vuelven a revisar.

**Regla de trabajo (Lu, 21-dic-2026):** cuando hay varias opciones, primero se investiga y compara con fuentes y precios actuales, y Lu elige. Se cuida el bolsillo: lo gratis o más barato primero.

---

## D-01. La versión 1 es solo el backend (la API)

- **Fecha:** 21-dic-2026
- **Opciones:** hacer backend y pantallas juntos, o terminar primero el backend.
- **Elegido:** terminar primero el backend. Las pantallas quedan para la versión 2.
- **Por qué:** es lo que Lu sabe hacer y puede defender. FastAPI trae una página de prueba (/docs) donde se usa todo sin pantallas propias.

## D-02. Sin inteligencia artificial en la versión 1

- **Fecha:** 21-dic-2026
- **Elegido:** no usar IA por ahora.
- **Por qué:** lo que necesita la versión 1 (barreras, búsqueda, propuestas y revisión) funciona sin IA. Así es más simple, más barato y más seguro.

## D-03. Base de datos: PostgreSQL (no MariaDB)

- **Fecha:** 21-dic-2026
- **Aclaración:** los dos programas son gratis. Lo que cuesta es el servicio donde se aloja la base.

| Opción | Costo | Observación |
|---|---|---|
| PostgreSQL en Neon | $0 | 1 GB, no vence. Se duerme a los 5 min sin uso. |
| PostgreSQL en Aiven | $0 | 1 GB, no vence. Se apaga si no se usa. |
| PostgreSQL en Supabase | $0 | 500 MB. Se pausa tras 1 semana sin uso. |
| MySQL/MariaDB en Aiven | US$5 por mes | El plan gratis fue retirado. |
| MySQL en AWS | Gratis hasta 6 meses | Después se paga. |
| MySQL en PythonAnywhere | Desde US$10 por mes | |
| Hosting argentino con MariaDB (ej. AMPM) | Desde $8.000 por mes | No confirma que corra Python. |

- **Elegido:** PostgreSQL (SQLite mientras se desarrolla en la compu).
- **Por qué:** es la única opción gratis y sin vencimiento. El código ya está armado para PostgreSQL y no hay que rehacer nada.
- **¿Alcanza 1 GB?** Sí, por mucho tiempo. Una ficha es solo texto (unos 10 KB, cálculo aproximado): entran del orden de 100.000 fichas. Los archivos pesados, como PDF, no van en la base.
- **Fuentes:** [Neon](https://neon.com/docs/introduction/free-plan) · [Aiven, MySQL gratis retirado](https://aiven.io/free-mysql-database) · [Supabase](https://supabase.com/pricing) · [PythonAnywhere](https://www.pythonanywhere.com/pricing/) · [Comparación de bases gratis (oct. 2026)](https://codewithsql.com/cloud-databases/free-database-hosting) · [AMPM Hosting](https://ampmhosting.com.ar/hosting-cpanel/)

## D-04. Dónde se publica: Render (API) + Neon (base)

- **Fecha:** 21-dic-2026
- **Por qué van separadas:** la base es el archivo de la escuela (guarda las carpetas) y la API es la secretaría (atiende y busca en el archivo). Render reinicia la API al dormirse o al subir cambios; si la base estuviera adentro, se perderían los datos. Además, la base gratis de Render se borra a los 30 días.

| Opción para la API | Costo | Por qué no se eligió |
|---|---|---|
| **Render** | $0, sin tarjeta | **Elegida.** |
| Google Cloud Run | $0 | Pide tarjeta y necesita Docker. |
| Koyeb | $0 | Retiene US$29 de la tarjeta para verificarla. |
| Railway | US$5 de uso por mes | No permite dominio propio en el plan gratis. |
| Vercel | $0 | Solo uso no comercial; funciona distinto (por partes). |
| PythonAnywhere | $0 | No permite dominio propio; no confirma soporte para FastAPI. |

- **Elegido:** Render + Neon. Total: $0 por mes.
- **Por qué Render:** gratis, sin tarjeta, permite el dominio aulaposible.ar, toma el código desde GitHub y no necesita Docker.
- **La contra:** si nadie entra por 15 minutos, la API se duerme y la primera visita espera cerca de 1 minuto. Decidido (Lu, 21-dic-2026): **sin "despertador" por ahora** (la app funciona igual; es una cuenta menos que cuidar). Cuando haya pantallas, la espera se acompaña con un mensaje amable, invitante y persuasivo. Si hace falta, el despertador se suma después sin tocar el código. Si crece el uso, pasar a Render pago (US$7 por mes) sin cambiar el código.
- **Fuentes:** [Render gratis](https://render.com/docs/free) · [Precios de Render](https://render.com/pricing) · [Neon gratis](https://neon.com/docs/introduction/free-plan) · [Comparación de hosting gratis 2026](https://snapdeploy.dev/state-of-free-hosting) · [Koyeb](https://www.koyeb.com/docs/faqs/pricing) · [Railway](https://docs.railway.com/pricing/free-plan) · [Google Cloud gratis](https://docs.cloud.google.com/free) · [Vercel Hobby](https://vercel.com/docs/plans/hobby)

## D-05. Sin Docker por ahora

- **Fecha:** 21-dic-2026
- **Opciones:**
  - A. Sin Docker: SQLite en la compu y una segunda base gratis en Neon, solo para pruebas contra PostgreSQL real.
  - B. Con Docker en la compu, para tener PostgreSQL local. Consume bastante memoria en Windows.
- **Elegido:** A.
- **Por qué:** Lu es la única que programa, así que Docker no ahorra trabajo. Render no lo necesita. Si se suma otra persona a programar, se revisa.

## D-06. Borrado automático de propuestas a los 3 meses

- **Fecha:** 21-dic-2026
- **Qué se decidió:** toda propuesta no publicada se borra sola a los 3 meses, con el email y todos sus datos. Motivo: la Ley 25.326 pide no guardar datos personales más tiempo del necesario.

| Opción | Costo | Observación |
|---|---|---|
| A. Tarea programada de Render | Desde US$1 por mes | No es gratis. |
| B. GitHub Actions | $0 | La clave de la base también quedaría guardada en GitHub. |
| **C. "Al despertar"** | $0 | **Elegida.** Borra lo vencido al arrancar la API y al entrar la administradora. |
| D. Dentro de Neon (pg_cron) | — | No funciona mientras la base duerme. |

- **Por qué C:** es gratis y la clave de la base no sale de Render. Contra: si nadie entra por días, borra con algunos días de atraso.
- **Fuentes:** [Tareas de Render](https://render.com/docs/cronjobs) · [GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [pg_cron en Neon](https://neon.com/docs/extensions/pg_cron)

## D-07. Repositorio de GitHub público, con 6 capas de seguridad

- **Fecha:** 21-dic-2026
- **Opciones:** público (gratis, sirve de portafolio, cualquiera ve el código) o privado (gratis, solo lo ve Lu).
- **Elegido:** público, para el portafolio.
- **Por qué es seguro:** que el código se vea no es el peligro; el peligro es publicar claves. Por eso se agregan 6 capas (detalle en el documento 3): verificación en dos pasos, `.env` fuera del repo, protección contra claves, contenido de las fichas fuera del repo, avisos de Dependabot y /revision-seguridad antes de cada subida.

## D-08. Cuadernillos de lectoescritura fuera de la versión 1

- **Fecha:** 21-dic-2026
- **Opciones que se habían comparado para los PDF:** dentro del proyecto (gratis, pero si se pasan 5 GB de descargas por mes Render suspende el sitio), Cloudflare R2 (10 GB gratis) o Google Drive con enlace.
- **Elegido:** sacarlos de la versión 1.
- **Por qué:** ya existen muchos cuadernillos. Queda como idea para después: enviarlos a quien deje su contacto.
- **Fuentes:** [Render gratis](https://render.com/docs/free) · [Cloudflare R2](https://developers.cloudflare.com/r2/platform/pricing/)

## D-09. Lista de contactos solo con permiso aparte

- **Fecha:** 21-dic-2026
- **Qué se decidió:** las colegas que proponen pueden elegir, con una casilla aparte, opcional y sin marcar, recibir novedades y capacitaciones de la academia de Lu. El email de la propuesta se borra al publicarla. Cada envío lleva enlace de baja. Detalle legal en el documento 4 (privado, no está en el repositorio).
- **Texto elegido (opción 1 de 3):** "Quiero seguir sumando ideas para que todos aprendan. Avisame cuando haya nuevas estrategias, encuentros o capacitaciones de soyautoma.com." Debajo: "Podés darte de baja cuando quieras, con un clic."
- **Por qué:** permite armar la base de contactos sin violar la Ley 25.326 y con un tono de comunidad, no de venta.

## D-10. Cómo reconoce la API a cada visitante detrás de Render

- **Fecha:** 23-dic-2026
- **Opciones comparadas:** la etiqueta CF-Connecting-IP (la pone Cloudflare), la etiqueta True-Client-IP, o contar los intermediarios en X-Forwarded-For.
- **Elegido:** CF-Connecting-IP.
- **Por qué:** tiene doble garantía. Cloudflare documenta que rechaza cualquier visita que la traiga inventada (error 1000), y lo comprobamos con una prueba propia. True-Client-IP también resistió la prueba, pero Cloudflare no documenta que la proteja siempre. Contar intermediarios funciona hoy, pero se rompe si Render cambia cuántos hay. Detalle en el documento 3.
- **Fuentes:** [Cloudflare: encabezados](https://developers.cloudflare.com/fundamentals/reference/http-request-headers) · [Cloudflare: error 1000](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1000/)

## D-11. La administradora puede borrar una estrategia

- **Fecha:** 23-dic-2026
- **Opciones comparadas:** sumar una ruta para borrar, publicar directamente una estrategia real, o no probar la publicación en la base de internet.
- **Elegido:** sumar la ruta (RF-13 del SRS).
- **Por qué:** permite probar el recorrido completo sin dejar estrategias de prueba a la vista, y sirve después para corregir una estrategia publicada por error. Se borra para siempre, sin papelera, y solo con la cuenta de la administradora.

---

## Pendientes y verificaciones

- **Render toma el código de GitHub:** confirmado. Render publica cualquier repositorio conectado y se actualiza solo con cada cambio subido. Fuente: [Render y GitHub](https://render.com/docs/github)
- **Inscripción de la base en la AAIP:** el trámite es **gratuito** y se hace en línea por Trámites a Distancia (TAD), con clave fiscal nivel 2. Son dos pasos: inscribir a Lu como responsable (da un código RL por email) y después inscribir la base. Lu decidió (21-dic-2026) hacerlo cuando la base de contactos exista, **antes de publicar la casilla de contactos**. Fuente: [AAIP, inscribir bases privadas](https://www.argentina.gob.ar/servicio/inscribir-un-responsable-de-bases-de-datos-personales-privadas)
- **Academia:** soyautoma.com (Lu, 21-dic-2026). Debe verse lo más visible posible dentro de Aula Posible (pantallas: versión 2). Los emails a las colegas van firmados por **Aula Posible** (un nombre que ya conocen) e incluyen una invitación a conocer soyautoma.com.
- **"Despertador":** descartado por ahora (Lu, 21-dic-2026). Opciones vistas por si se suma después: cron-job.org, UptimeRobot o GitHub Actions.
