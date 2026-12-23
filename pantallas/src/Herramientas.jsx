import { useEffect, useState } from 'react'
import FondoLibros from './FondoLibros'

// Barra de ayudas de accesibilidad, arriba de todo:
// 1. Tamaño de letra: normal, grande o muy grande (WCAG 1.4.4).
// 2. Pausar o mover los libritos del fondo (WCAG 2.2.2).
// Las dos elecciones se guardan en este aparato (localStorage): solo la
// preferencia, ningún dato personal. Así la persona no tiene que elegir
// de nuevo cada vez que entra.

const TAMANOS = [
  { valor: '100%', texto: 'A', nombre: 'Letra normal' },
  { valor: '125%', texto: 'A+', nombre: 'Letra grande' },
  { valor: '150%', texto: 'A++', nombre: 'Letra muy grande' },
]
const CLAVE_LETRA = 'aulaposible-letra'
const CLAVE_LIBROS = 'aulaposible-libros'

function letraGuardada() {
  const guardada = localStorage.getItem(CLAVE_LETRA)
  return TAMANOS.some((t) => t.valor === guardada) ? guardada : '100%'
}

function empiezanQuietos() {
  const guardado = localStorage.getItem(CLAVE_LIBROS)
  if (guardado) return guardado === 'quietos'
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

function Herramientas() {
  const [letra, setLetra] = useState(letraGuardada)
  const [quietos, setQuietos] = useState(empiezanQuietos)

  // Cambiar el tamaño de la letra de la raíz agranda toda la página,
  // porque los tamaños están medidos en rem.
  useEffect(() => {
    document.documentElement.style.fontSize = letra
    localStorage.setItem(CLAVE_LETRA, letra)
  }, [letra])

  function cambiarLibros() {
    const nuevo = !quietos
    setQuietos(nuevo)
    localStorage.setItem(CLAVE_LIBROS, nuevo ? 'quietos' : 'moviendo')
  }

  return (
    <>
      <section className="herramientas" aria-label="Ayudas de lectura">
        <div className="letra" role="group" aria-label="Tamaño de letra">
          {TAMANOS.map((t) => (
            <button
              key={t.valor}
              type="button"
              aria-label={t.nombre}
              aria-pressed={letra === t.valor}
              onClick={() => setLetra(t.valor)}
            >
              {t.texto}
            </button>
          ))}
        </div>
        <button type="button" className="pausa-libros" onClick={cambiarLibros}>
          {quietos ? 'Mover libros' : 'Pausar libros'}
        </button>
      </section>
      <FondoLibros quietos={quietos} />
    </>
  )
}

export default Herramientas
