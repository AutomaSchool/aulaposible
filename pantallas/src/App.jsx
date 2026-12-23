import { useEffect, useRef, useState } from 'react'
import { pedir } from './api'
import Herramientas from './Herramientas'
import './App.css'

// Si la API tarda más que esto, mostramos el mensaje de «despertando».
const ESPERA_ANTES_DEL_AVISO = 3000

function App() {
  const [grupos, setGrupos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [despertando, setDespertando] = useState(false)
  const [error, setError] = useState('')
  const [palabra, setPalabra] = useState('')
  const [resultado, setResultado] = useState(null)

  // Al abrir la página, pedimos las barreras a la API.
  useEffect(() => {
    const aviso = setTimeout(() => setDespertando(true), ESPERA_ANTES_DEL_AVISO)
    pedir('/barreras')
      .then(setGrupos)
      .catch(() => setError('No pudimos traer las barreras. Probá recargar la página en un minuto.'))
      .finally(() => {
        clearTimeout(aviso)
        setCargando(false)
        setDespertando(false)
      })
    return () => clearTimeout(aviso)
  }, [])

  // Muestra las estrategias que devolvió la API, con un título arriba.
  async function mostrar(titulo, ruta) {
    setResultado({ titulo, estrategias: null, error: '' })
    try {
      const estrategias = await pedir(ruta)
      setResultado({ titulo, estrategias, error: '' })
    } catch (e) {
      setResultado({ titulo, estrategias: [], error: e.message })
    }
  }

  function buscar(evento) {
    evento.preventDefault()
    const texto = palabra.trim()
    if (texto === '') return
    mostrar(`Resultados para «${texto}»`, `/buscar?palabra=${encodeURIComponent(texto)}`)
  }

  function elegirBarrera(barrera) {
    mostrar(barrera.nombre, `/barreras/${barrera.id}/estrategias`)
  }

  return (
    <div className="pagina">
      <Herramientas />
      <header className="marca">
        Aula Posible
        <small>Estrategias para que todos aprendan</small>
      </header>

      <main>
        <h1 className="pregunta">¿Qué está pasando en tu aula?</h1>

        <form className="buscador" onSubmit={buscar} role="search">
          <label htmlFor="palabra" className="oculto">Buscar una estrategia</label>
          <input
            id="palabra"
            type="search"
            value={palabra}
            onChange={(e) => setPalabra(e.target.value)}
            placeholder="Escribí, por ejemplo: consigna"
            maxLength={50}
          />
          <button type="submit">Buscar</button>
        </form>

        {resultado && <Resultado {...resultado} alCerrar={() => setResultado(null)} />}

        <p className="etiqueta">O elegí una barrera</p>

        {cargando && (
          <div className="espera" role="status">
            {despertando
              ? 'Estamos despertando Aula Posible. Puede tardar hasta un minuto: gracias por esperar.'
              : 'Cargando las barreras…'}
          </div>
        )}

        {error && <p className="error" role="alert">{error}</p>}

        {grupos.map((grupo, i) => (
          <details key={grupo.grupo} className={`grupo grupo-${i + 1}`} open={i === 0}>
            <summary>
              <h2 className="grupo-titulo">{grupo.grupo}</h2>
            </summary>
            <div className="chips">
              {grupo.barreras.map((barrera) => (
                <button key={barrera.id} type="button" className="chip" onClick={() => elegirBarrera(barrera)}>
                  {barrera.nombre}
                </button>
              ))}
              {grupo.ver_tambien.map((barrera) => (
                <button key={`vt-${barrera.id}`} type="button" className="chip chip-ver" onClick={() => elegirBarrera(barrera)}>
                  {barrera.nombre} <span>(ver también)</span>
                </button>
              ))}
            </div>
          </details>
        ))}

        <aside className="invitacion">
          <b>¿Tenés una estrategia que te funciona?</b>
          <span>Compartila y ayudá a otros docentes.</span>
          <button type="button" className="boton">Compartir mi estrategia</button>
        </aside>
      </main>
    </div>
  )
}

// Caja con las estrategias encontradas (o un aviso si no hay).
// Al aparecer, el foco salta al título: quien usa lector de pantalla lo
// escucha enseguida, y en el celular la página se mueve hasta ahí.
function Resultado({ titulo, estrategias, error, alCerrar }) {
  const tituloRef = useRef(null)
  useEffect(() => {
    tituloRef.current?.focus()
  }, [titulo])

  return (
    <section className="resultado" aria-live="polite">
      <div className="resultado-arriba">
        <h2 ref={tituloRef} tabIndex={-1}>{titulo}</h2>
        <button type="button" className="cerrar" onClick={alCerrar} aria-label="Cerrar resultados">✕</button>
      </div>
      {estrategias === null && <p>Buscando…</p>}
      {error && <p className="error">{error}</p>}
      {estrategias?.length === 0 && !error && (
        <p>Todavía no hay estrategias publicadas acá. ¿Tenés una que te funcione? Compartila.</p>
      )}
      {estrategias?.length > 0 && (
        <ul className="lista">
          {estrategias.map((e) => (
            <li key={e.id}>
              <b>{e.titulo}</b>
              <span className="datos">
                <span className="pastilla">{e.principio}</span>
                <span className="pastilla">{e.necesita_recursos ? 'Con recursos' : 'Sin recursos'}</span>
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export default App
