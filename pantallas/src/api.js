// Dirección de la API. En la compu se usa «/api» (Vite la lleva a Render).
// Al publicar, se define VITE_API_URL con la dirección real.
const BASE = import.meta.env.VITE_API_URL ?? '/api'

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
