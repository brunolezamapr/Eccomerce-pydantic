from pydantic import ValidationError
from store.modelos import OrdenCompra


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

    @property
    def ingresos_totales(self) -> float:
        return sum(orden.total_pagar for orden in self._ordenes_procesadas)

    def __len__(self) -> int:
        return len(self._ordenes_procesadas)

    def __getitem__(self, index: int) -> OrdenCompra:
        return self._ordenes_procesadas[index]

    