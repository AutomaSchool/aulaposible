import { useEffect, useRef } from 'react'

// «Acerca de»: qué es Aula Posible, la idea de barrera, los principios DUA,
// de dónde salen las estrategias y cómo se cuidan los datos.
// Textos revisados y aprobados por Lu (23-dic). Una sola mención a CAST,
// sin copiar su texto (decisión del 30-nov). Su nombre va como «Prof. Lucrecia Y. Y.».
function AcercaDe({ alVolver }) {
  const tituloRef = useRef(null)

  // Al abrir, la página sube y el foco va al título (para el lector de pantalla).
  useEffect(() => {
    window.scrollTo(0, 0)
    tituloRef.current?.focus()
  }, [])

  return (
    <article className="ficha acerca">
      <button type="button" className="volver" onClick={alVolver}>
        ← Volver
      </button>

      <h1 ref={tituloRef} tabIndex={-1} className="ficha-titulo">
        Acerca de Aula Posible
      </h1>

      <h2 className="ficha-subtitulo">Qué es</h2>
      <p>
        Aula Posible es un banco de estrategias para docentes de escuela común, basadas en el
        Diseño Universal para el Aprendizaje (DUA). Contás qué pasa en tu aula y encontrás algo
        concreto para hacer mañana.
      </p>

      <h2 className="ficha-subtitulo">Por barrera, nunca por discapacidad</h2>
      <p>
        Las estrategias se ordenan por la barrera que quitan, no por la discapacidad del alumno.
        Las barreras están en el contexto: la consigna, los materiales, el espacio, la forma de
        evaluar.
      </p>
      <p>
        La discapacidad dice lo que el estudiante no puede. La barrera, en cambio, nos interpela
        como docentes y como escuela, y nos invita a mejorar las propuestas para que todos
        aprendan.
      </p>

      <h2 className="ficha-subtitulo">Los tres principios del DUA</h2>
      <p>Cada estrategia dice qué principio pone en juego:</p>
      <ul className="principios">
        <li>
          <b>Compromiso:</b> despierta las ganas de aprender.
        </li>
        <li>
          <b>Representación:</b> muestra la información de varias formas.
        </li>
        <li>
          <b>Acción y expresión:</b> deja mostrar lo aprendido de varias formas.
        </li>
      </ul>
      <p className="acerca-nota">
        Basado en el marco del Diseño Universal para el Aprendizaje (CAST, 2024).
      </p>

      <h2 className="ficha-subtitulo">De dónde salen las estrategias</h2>
      <p>
        Se arman a partir de fuentes abiertas: documentos oficiales de educación, leyes e
        investigaciones, con palabras propias. La Prof. Lucrecia Y. Y. revisa y aprueba cada una
        antes de publicarla. Cada ficha muestra sus fuentes.
      </p>

      <h2 className="ficha-subtitulo">Tus datos</h2>
      <p>
        Aula Posible nunca guarda datos de alumnos. Para consultar no necesitás cuenta ni dejar
        ningún dato. El tamaño de letra que elegís se recuerda solo en tu dispositivo.
      </p>

      <h2 className="ficha-subtitulo">Quién la hace</h2>
      <p>
        Idea, formato y desarrollo: <b>Prof. Lucrecia Y. Y.</b>, docente de educación especial.
      </p>
      <a className="boton acerca-academia" href="https://soyautoma.com" target="_blank" rel="noopener noreferrer">
        Conocé su academia: soyautoma.com
        <span className="oculto"> (se abre en otra pestaña)</span>
      </a>
    </article>
  )
}

export default AcercaDe
