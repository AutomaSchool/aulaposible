// Dirección de la API.
// - En la compu («npm run dev») se usa «/api»: Vite la lleva a Render.
// - Publicada (Cloudflare), se usa la dirección real de la API en Render.
// Si algún día cambia, se puede pisar con la variable VITE_API_URL.
const BASE =
  import.meta.env.VITE_API_URL ??
  (import.meta.env.PROD ? 'https://aulaposible.onrender.com' : '/api')

// Pide algo a la API y devuelve los datos.
// Si la API responde con un error, lanza un Error con su mensaje.
export async function pedir(ruta) {
  const respuesta = await fetch(`${BASE}${ruta}`)
  const datos = await respuesta.json().catch(() => null)
  if (!respuesta.ok) {
    const mensaje = typeof datos?.detail === 'string' ? datos.detail : 'Algo salió mal. Probá de nuevo.'
    throw new Error(mensaje)
  }
  return datos
}
