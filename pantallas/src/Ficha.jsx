import { useEffect, useRef, useState } from 'react'
import { pedir } from './api'

// Pantalla 2: la ficha de una estrategia.
// Primero los pasos, para usarla ya. El fundamento, las fuentes y la autora
// quedan plegados abajo, a un toque (decisión de Lu, 30-nov).
// «Compartida por»: quién acerca la estrategia (Equipo de Aula Posible o la
// colega que la aportó). Los autores originales van en las fuentes.
function Ficha({ id, alVolver }) {
  const [ficha, setFicha] = useState(null)
  const [error, setError] = useState('')
  const tituloRef = useRef(null)

  useEffect(() => {
    pedir(`/estrategias/${id}`)
      .then(setFicha)
      .catch((e) => setError(e.message))
  }, [id])

  // Al abrir la ficha, la página sube y el foco va al título:
  // el lector de pantalla lo lee enseguida.
  useEffect(() => {
    window.scrollTo(0, 0)
    tituloRef.current?.focus()
  }, [ficha])

  return (
    <article className="ficha">
      <button type="button" className="volver" onClick={alVolver}>
        ← Volver
      </button>

      {!ficha && !error && <p role="status">Abriendo la estrategia…</p>}
      {error && <p className="error" role="alert">{error}</p>}

      {ficha && (
        <>
          <h1 ref={tituloRef} tabIndex={-1} className="ficha-titulo">
            {ficha.titulo}
          </h1>

          <p className="oculto">Ayuda con estas barreras:</p>
          <ul className="ficha-barreras">
            {ficha.barreras.map((b) => (
              <li key={b.id}>{b.nombre}</li>
            ))}
          </ul>

          <p className="datos">
            <span className="pastilla">Principio DUA: {ficha.principio}</span>
            <span className="pastilla">
              {ficha.necesita_recursos ? 'Con recursos' : 'Sin recursos'}
            </span>
          </p>

          <h2 className="ficha-subtitulo">Cómo se hace</h2>
          <ol className="pasos">
            {ficha.pasos.map((paso, i) => (
              <li key={i}>{paso}</li>
            ))}
          </ol>

          <details className="plegable">
            <summary>Por qué funciona y fuentes</summary>
            <p>{ficha.fundamento}</p>
            <ul className="fuentes">
              {ficha.fuentes.map((fuente, i) => (
                <li key={i}>{fuente}</li>
              ))}
            </ul>
          </details>

          <details className="plegable">
            <summary>Compartida por</summary>
            <p>{ficha.autora}</p>
          </details>
        </>
      )}
    </article>
  )
}

export default Ficha
