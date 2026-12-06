from fastapi import FastAPI,status,HTTPException
from store.procesador import GestorOrdenes
from store.modelos import OrdenCompra

app = FastAPI(title="API Pipeline de Órdenes E-commerce",version="1.0.0")
gestor = GestorOrdenes()

@app.get("/ordenes",response_model=list[OrdenCompra])
def listar_ordenes():
    return gestor._ordenes_procesadas

@app.post("/ordenes",status_code=status.HTTP_201_CREATED,response_model=OrdenCompra)
def crear_ordenes(orden:OrdenCompra):   
    gestor._ordenes_procesadas.append(orden)
    return orden

@app.get("/ordenes/{folio}",response_model=OrdenCompra)
def obtener_orden_por_folio(folio:str):

    for orden in gestor:
        if orden.folio == folio.upper():
            return orden

    raise HTTPException(status_code=404,detail=f"Folio {folio} no encontrado")

@app.get("/auditoria/metricas")
def obtener_metricas():

    return {
        "total_ordenes_validas": len(gestor),
        "ingresos_totales": round(gestor.ingresos_totales,2)

    }

 

    
