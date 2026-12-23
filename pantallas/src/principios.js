// Qué significa cada principio DUA, en palabras simples y propias
// (nada copiado de CAST). Lu pidió aclararlo: «Compromiso» solo no se
// entendía («¿de quién? ¿del docente?»).
const EXPLICACIONES = {
  Compromiso: 'despierta las ganas de aprender',
  'Representación': 'muestra la información de varias formas',
  'Acción y expresión': 'deja mostrar lo aprendido de varias formas',
}

export function principioExplicado(principio) {
  const explicacion = EXPLICACIONES[principio]
  return explicacion
    ? `Principio DUA: ${principio} (${explicacion})`
    : `Principio DUA: ${principio}`
}
