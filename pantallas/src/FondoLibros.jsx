// Fondo animado: libritos de luz que vuelan despacio de abajo hacia arriba.
// Es lo único que se mueve en la página. Dibujo propio, hecho con código.
// Se pausan con el botón «Pausar libros» (ver Herramientas.jsx).

// Cada libro: posición (izquierda, en %), tamaño (px), cuánto tarda en
// cruzar la pantalla (s) y en qué momento de su viaje arranca (s).
const LIBROS = [
  { izquierda: 4, tamano: 46, duracion: 38, demora: -4 },
  { izquierda: 13, tamano: 30, duracion: 46, demora: -22 },
  { izquierda: 22, tamano: 56, duracion: 52, demora: -12 },
  { izquierda: 31, tamano: 34, duracion: 40, demora: -30 },
  { izquierda: 40, tamano: 48, duracion: 48, demora: -40 },
  { izquierda: 50, tamano: 28, duracion: 36, demora: -18 },
  { izquierda: 59, tamano: 52, duracion: 56, demora: -36 },
  { izquierda: 68, tamano: 32, duracion: 44, demora: -10 },
  { izquierda: 76, tamano: 58, duracion: 50, demora: -26 },
  { izquierda: 84, tamano: 36, duracion: 42, demora: -2 },
  { izquierda: 91, tamano: 50, duracion: 54, demora: -46 },
  { izquierda: 97, tamano: 30, duracion: 40, demora: -32 },
]

function Libro() {
  return (
    <svg viewBox="0 0 64 44" aria-hidden="true">
      <path d="M32 8 C24 2 12 1 3 4 L3 38 C12 35 24 36 32 42 Z" />
      <path d="M32 8 C40 2 52 1 61 4 L61 38 C52 35 40 36 32 42 Z" />
    </svg>
  )
}

function FondoLibros({ quietos }) {
  return (
    <div className={quietos ? 'fondo-libros quietos' : 'fondo-libros'} aria-hidden="true">
      {LIBROS.map((libro, i) => (
        <span
          key={i}
          className="libro-volador"
          style={{
            left: `${libro.izquierda}%`,
            width: `${libro.tamano}px`,
            animationDuration: `${libro.duracion}s`,
            animationDelay: `${libro.demora}s`,
          }}
        >
          <Libro />
        </span>
      ))}
    </div>
  )
}

export default FondoLibros
