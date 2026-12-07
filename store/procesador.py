from pydantic import ValidationError
from store.modelos import OrdenCompra
from pydantic import TypeAdapter
from pathlib import Path

adaptador_ordenes = TypeAdapter(list[OrdenCompra])


class GestorOrdenes:
    def __init__(self):
        self._ordenes_procesadas: list[OrdenCompra] = []
        self._errores_auditoria: list[list[dict]] = []

    def ingestar_desde_json(self, json_raw: str) -> OrdenCompra | None:
        try:
            orden = OrdenCompra.model_validate_json(json_raw)
            self._ordenes_procesadas.append(orden)
            return orden
        except ValidationError as e:
            self._errores_auditoria.append(e.errors())
            return None

    def exportar_resumen_json(self, orden: OrdenCompra) -> str:
        return orden.model_dump_json(indent=2)

    def guardar_en_disco(self,ruta: str = "ordenes_db.json") -> None:
        Path(ruta).write_bytes(adaptador_ordenes.dump_json(self._ordenes_procesadas,indent=2))
        

    def cargar_desde_disco(self,ruta: str = "ordenes_db.json") -> None:
        archivo = Path(ruta)
        if archivo.exists():
            self._ordenes_procesadas = adaptador_ordenes.validate_json(archivo.read_bytes())

    def eliminar_por_folio(self,folio:str) -> bool:
        folio_norm = folio.strip().upper()
        for orden in self._ordenes_procesadas:
            if orden.folio == folio_norm:
                self._ordenes_procesadas.remove(orden)
                return True

        return False
            

    @property
    def ingresos_totales(self) -> float:
        return sum(orden.total_pagar for orden in self._ordenes_procesadas)

    def __len__(self) -> int:
        return len(self._ordenes_procesadas)

    def __getitem__(self, index: int) -> OrdenCompra:
        return self._ordenes_procesadas[index]

    