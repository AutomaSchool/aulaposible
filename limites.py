import ipaddress
import time
from collections import deque
from threading import Lock

from fastapi import HTTPException, Request


def lugar_de_la_visita(request: Request) -> str:
    """Devuelve la dirección (IP) real de quien visita.

    En Render, todas las visitas pasan antes por Cloudflare, que anota la
    dirección real en la etiqueta «CF-Connecting-IP». Cloudflare rechaza
    cualquier visita que traiga esa etiqueta inventada (error 1000), así
    que un tramposo no la puede falsificar. Lo comprobamos el 22 y el 23
    de diciembre de 2026. Otras etiquetas, como X-Forwarded-For, sí se
    pueden inventar: por eso no las usamos.

    En la compu de Lu no hay Cloudflare: ahí se usa la dirección de siempre.
    """
    etiqueta = request.headers.get("cf-connecting-ip", "").strip()
    if etiqueta:
        try:
            return str(ipaddress.ip_address(etiqueta))
        except ValueError:
            pass  # No es una dirección válida: no la tomamos en cuenta.
    return request.client.host if request.client else "desconocido"


class LimiteDeIntentos:
    """Portera que cuenta cuántas veces llega alguien desde el mismo lugar (IP).

    Ejemplo: LimiteDeIntentos(maximo=5, segundos=3600) deja pasar
    5 pedidos por hora desde cada lugar y frena los demás.
    La cuenta vive en la memoria: si la API se reinicia, empieza de cero.
    """

    def __init__(self, maximo: int, segundos: int, mensaje: str):
        self.maximo = maximo
        self.segundos = segundos
        self.mensaje = mensaje
        self.registro: dict[str, deque[float]] = {}
        self.candado = Lock()

    def __call__(self, request: Request) -> None:
        lugar = lugar_de_la_visita(request)
        ahora = time.monotonic()

        with self.candado:
            self._limpiar_viejos(ahora)
            visitas = self.registro.setdefault(lugar, deque())
            if len(visitas) >= self.maximo:
                espera = int(self.segundos - (ahora - visitas[0])) + 1
                raise HTTPException(
                    status_code=429,
                    detail=self.mensaje,
                    headers={"Retry-After": str(espera)},
                )
            visitas.append(ahora)

    def _limpiar_viejos(self, ahora: float) -> None:
        """Borra las visitas vencidas, para que la memoria no se llene."""
        for lugar in list(self.registro):
            visitas = self.registro[lugar]
            while visitas and ahora - visitas[0] > self.segundos:
                visitas.popleft()
            if not visitas:
                del self.registro[lugar]

