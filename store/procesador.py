
from store.modelos import OrdenCompra
from sqlmodel import Session,select,func 
from store.modelos import (
    OrdenCompra,Cliente,ItemOrden,OrdenCompraDB,ClienteDB,ItemOrdenDB
)


class GestorOrdenes:
    def __init__(self,session:Session):
        self.session = session


    def _convertir_a_pydantic(self,orden_db: OrdenCompraDB) -> OrdenCompra:
        cliente = Cliente(id_cliente=orden_db.cliente.codigo_cliente,
                           nombre=orden_db.cliente.nombre,email=orden_db.cliente.email)
        
        items = [
            ItemOrden(
                sku=item.sku,
                precio_unitario=item.precio_unitario,
                cantidad=item.cantidad
            )
            for item in orden_db.items
        ]
        
        return OrdenCompra(
            folio=orden_db.folio,
            cliente=cliente,
            items=items,
            descuento_pct=orden_db.descuento_pct or 0.0,
            fecha_creacion=orden_db.fecha_creacion,
        )
            
            
        

    def agregar_orden(self, orden: OrdenCompra) -> OrdenCompra:
        """Valida duplicados por folio, persiste cliente, orden e ítems y retorna el modelo Pydantic."""
        folio_existente = self.session.exec(
            select(OrdenCompraDB).where(OrdenCompraDB.folio == orden.folio)
        ).first()
        if folio_existente:
            raise ValueError(f"El folio '{orden.folio}' ya se encuentra registrado.")

        cliente_db = self.session.exec(
            select(ClienteDB).where(
                ClienteDB.codigo_cliente == orden.cliente.id_cliente
            )
        ).first()

        if not cliente_db:
            cliente_db = ClienteDB(
                nombre=orden.cliente.nombre,
                email=orden.cliente.email,
                codigo_cliente=orden.cliente.id_cliente,
            )
            self.session.add(cliente_db)
            self.session.flush()

        items_db = [
            ItemOrdenDB(
                sku=item.sku,
                precio_unitario=item.precio_unitario,
                cantidad=item.cantidad,
                subtotal=item.subtotal,
            )
            for item in orden.items
        ]

        orden_db = OrdenCompraDB(
            folio=orden.folio,
            cliente_id=cliente_db.id,
            descuento_pct=orden.descuento_pct,
            fecha_creacion=orden.fecha_creacion,
            total_pagar=orden.total_pagar,
            items=items_db,
        )

        self.session.add(orden_db)
        self.session.commit()
        self.session.refresh(orden_db)
        return self._convertir_a_pydantic(orden_db)
            

    def obtener_por_folio(self,folio: str) -> OrdenCompra | None:
        stmt = select(OrdenCompraDB).where(OrdenCompraDB.folio == folio.strip().upper()) 
        orden_db = self.session.exec(stmt).first()
        if orden_db:
            return self._convertir_a_pydantic(orden_db)
        
        return None
    

    def eliminar_por_folio(self,folio:str) -> bool:
        stmt = select(OrdenCompraDB).where(OrdenCompraDB.folio == folio.strip().upper())
        orden_db = self.session.exec(stmt).first()
        if not orden_db:
            return False
        self.session.delete(orden_db)
        self.session.commit()
        return True

    def filtrar_ordenes(self,id_cliente:str | None = None,
                        monto_minimo: float | None = None,
                        skip: int = 0,
                        limit: int = 100) -> list[OrdenCompra]:
        stmt = select(OrdenCompraDB)
        if id_cliente:
            stmt = stmt.join(ClienteDB).where(
                ClienteDB.codigo_cliente == id_cliente.strip().upper())

        if monto_minimo is not None:
            stmt = stmt.where(OrdenCompraDB.total_pagar >= monto_minimo)

        stmt = stmt.offset(skip).limit(limit)
        resultados = self.session.exec(stmt).all()
        return [self._convertir_a_pydantic(orden) for orden in resultados]
        
        
    @property
    def total_ordenes_validas(self):
        return self.session.exec(select(func.count(OrdenCompraDB.id))).one()
    
    @property
    def ingresos_totales(self) -> float:
        return self.session.exec(select(func.sum(OrdenCompraDB.total_pagar))).one() or 0.0

    def __len__(self) -> int:
        return self.total_ordenes_validas

    def __getitem__(self, index: int) -> OrdenCompra:
        if index < 0:
            raise IndexError("El indice no puede ser negativo")
        orden_db = self.session.exec(
            select(OrdenCompraDB).offset(index).limit(1)
        ).first()
        if not orden_db:
            raise IndexError("Indice fuera de rango")
        return self._convertir_a_pydantic(orden_db)
