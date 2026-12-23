import { useEffect, useRef, useState } from 'react'
import { pedir } from './api'
import AcercaDe from './AcercaDe'
import Ficha from './Ficha'
import Herramientas from './Herramientas'
import { principioExplicado } from './principios'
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
  // Número de la estrategia abierta en su ficha (null = ninguna).
  const [fichaAbierta, setFichaAbierta] = useState(null)
  // «Acerca de» abierto o no. Al cerrarlo, el foco vuelve a su botón.
  const [acercaAbierto, setAcercaAbierto] = useState(false)
  const botonAcercaRef = useRef(null)
  const acercaSeAbrio = useRef(false)

  useEffect(() => {
    if (acercaAbierto) acercaSeAbrio.current = true
    else if (acercaSeAbrio.current) botonAcercaRef.current?.focus()
  }, [acercaAbierto])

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

  // Muestra lo que devolvió la API, con un título arriba.
  // «clave» dice qué trajo: «estrategias» (una barrera) o «situaciones» (búsqueda).
  async function mostrar(titulo, ruta, clave) {
    setResultado({ titulo, clave, datos: null, error: '' })
    try {
      const datos = await pedir(ruta)
      setResultado({ titulo, clave, datos, error: '' })
    } catch (e) {
      setResultado({ titulo, clave, datos: [], error: e.message })
    }
  }

  function buscar(evento) {
    evento.preventDefault()
    const texto = palabra.trim()
    if (texto === '') return
    mostrar(`Esto puede estar pasando en tu aula`, `/buscar?palabra=${encodeURIComponent(texto)}`, 'situaciones')
  }

  function elegirBarrera(barrera) {
    mostrar(barrera.nombre, `/barreras/${barrera.id}/estrategias`, 'estrategias')
  }

  return (
    <div className="pagina">
      <Herramientas />
      <header className="marca">
        Aula Posible
        <small>Estrategias para que todos aprendan</small>
      </header>

      <main>
        {fichaAbierta !== null && (
          <Ficha id={fichaAbierta} alVolver={() => setFichaAbierta(null)} />
        )}
        {acercaAbierto && <AcercaDe alVolver={() => setAcercaAbierto(false)} />}

        {/* El inicio queda escondido (no borrado) mientras se ve una ficha:
            así, al volver, siguen ahí la búsqueda y los resultados. */}
        <div className="inicio" hidden={fichaAbierta !== null || acercaAbierto}>
        <h1 className="pregunta">¿Qué está pasando en tu aula?</h1>

        <form className="buscador" onSubmit={buscar} role="search">
          <label htmlFor="palabra" className="oculto">Contá qué pasa en tu aula</label>
          <input
            id="palabra"
            type="search"
            value={palabra}
            onChange={(e) => setPalabra(e.target.value)}
            placeholder="Por ejemplo: no copia, se levanta, no entiende la consigna"
            maxLength={50}
          />
          <button type="submit">Buscar</button>
        </form>

        {resultado && (
          <Resultado
            {...resultado}
            alCerrar={() => setResultado(null)}
            alElegir={setFichaAbierta}
            visible={fichaAbierta === null && !acercaAbierto}
          />
        )}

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
          <span>Vas a poder compartirla desde acá y ayudar a otros docentes.</span>
          {/* Cartel, no botón: el formulario para enviar estrategias todavía no existe. */}
          <span className="muy-pronto">Muy pronto</span>
        </aside>

        <footer className="pie">
          <button
            ref={botonAcercaRef}
            type="button"
            className="boton-pie"
            onClick={() => setAcercaAbierto(true)}
          >
            Acerca de Aula Posible
          </button>
        </footer>
        </div>
      </main>
    </div>
  )
}

// Caja con el resultado: las estrategias de una barrera, o las situaciones
// (barreras) que coinciden con lo que escribió la colega, cada una con sus
// estrategias debajo. Al aparecer, el foco salta al título: quien usa lector
// de pantalla lo escucha enseguida, y en el celular la página se mueve hasta ahí.
function Resultado({ titulo, clave, datos, error, alCerrar, alElegir, visible }) {
  const tituloRef = useRef(null)
  // También al volver de una ficha (visible pasa a verdadero).
  useEffect(() => {
    if (visible) tituloRef.current?.focus()
  }, [titulo, datos, visible])

  return (
    <section className="resultado" aria-live="polite">
      <div className="resultado-arriba">
        <h2 ref={tituloRef} tabIndex={-1}>{titulo}</h2>
        <button type="button" className="cerrar" onClick={alCerrar} aria-label="Cerrar resultados">✕</button>
      </div>
      {datos === null && <p>Buscando…</p>}
      {error && <p className="error">{error}</p>}

      {clave === 'estrategias' && datos && !error && (
        <ListaDeEstrategias estrategias={datos} alElegir={alElegir} />
      )}

      {clave === 'situaciones' && datos?.length === 0 && !error && (
        <p>No encontramos esa situación. Probá contarlo con otras palabras, o elegí una barrera de la lista de abajo.</p>
      )}
      {clave === 'situaciones' && datos?.map((s) => (
        <div key={s.id} className="situacion">
          <h3>{s.nombre}</h3>
          <p className="situacion-descripcion">{s.descripcion}</p>
          <ListaDeEstrategias estrategias={s.estrategias} alElegir={alElegir} />
        </div>
      ))}
    </section>
  )
}

// Lista de estrategias: se toca el título para abrir la ficha.
function ListaDeEstrategias({ estrategias, alElegir }) {
  if (estrategias.length === 0) {
    return <p>Todavía no hay estrategias publicadas acá. Muy pronto vas a poder compartir la tuya.</p>
  }
  return (
    <ul className="lista">
      {estrategias.map((e) => (
        <li key={e.id}>
          <button type="button" className="ver-estrategia" onClick={() => alElegir(e.id)}>
            {e.titulo}
          </button>
          <span className="datos">
            <span className="pastilla">{principioExplicado(e.principio)}</span>
          </span>
        </li>
      ))}
    </ul>
  )
}

export default App
