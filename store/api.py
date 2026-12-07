from fastapi import FastAPI,status,HTTPException,Depends,Query
from store.procesador import GestorOrdenes
from store.modelos import OrdenCompra
from store.seguridad import verificar_api_key
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app:FastAPI):
    gestor.cargar_desde_disco()
    yield
    gestor.guardar_en_disco()    


app = FastAPI(title="API Pipeline de Órdenes E-commerce",version="1.0.0",lifespan=lifespan)
gestor = GestorOrdenes()


@app.get("/ordenes",response_model=list[OrdenCompra])
def listar_ordenes(id_cliente: str | None = Query(default=None,pattern=r"^CLI-\d{4}$"),
                   monto_minimo: float | None = Query(default=None,ge=0.0)):

    resultados = list(gestor._ordenes_procesadas)
    if id_cliente is not None:
        for o in resultados:
            resultados = [o for o in resultados if o.cliente.id_cliente == id_cliente]

    if monto_minimo is not None:
        resultados = [o for o in resultados if o.total_pagar >= monto_minimo]

    return resultados
    
@app.post("/ordenes",status_code=status.HTTP_201_CREATED,response_model=OrdenCompra)
def crear_ordenes(orden:OrdenCompra):   
    if any(o.folio == orden.folio for o in gestor):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"El folio '{orden.folio}' ya fue procesado")
    gestor._ordenes_procesadas.append(orden)
    gestor.guardar_en_disco()
    return orden

@app.get("/ordenes/{folio}",response_model=OrdenCompra)
def obtener_orden_por_folio(folio:str):

    for orden in gestor:
        if orden.folio == folio.upper():
            return orden

    raise HTTPException(status_code=404,detail=f"Folio {folio} no encontrado")

@app.get("/auditoria/metricas",dependencies=[Depends(verificar_api_key)])
def obtener_metricas():

    return {
        "total_ordenes_validas": len(gestor),
        "ingresos_totales": round(gestor.ingresos_totales,2)

    }


 

    
