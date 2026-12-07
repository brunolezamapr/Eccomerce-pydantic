from fastapi import Request
import time

async def medir_tiempo_respuesta(request:Request,call_next):

    inicio = time.perf_counter()
    response = await call_next(request)
    duracion_ms =  (time.perf_counter() - inicio) * 1000

    response.headers["X-Process-Time-Ms"] = f"{duracion_ms:.2f}"
    return response

