"""
main.py - Suite de pruebas directas para el Pipeline de Órdenes E-Commerce con Pydantic v2.
Demuestra coerción automática de tipos, serialización de @computed_field,
inmutabilidad (frozen=True) y validación cruzada (@model_validator).
"""

from pydantic import ValidationError
from procesador import GestorOrdenes


if __name__ == "__main__":
    gestor = GestorOrdenes()

    print("=" * 70)
    print("1. INGESTA DE JSON CRUDO Y COERCIÓN AUTOMÁTICA DE TIPOS")
    print("=" * 70)

    # Payload con números como strings, espacios extra y SKU en minúsculas
    json_orden_valida = """
    {
        "folio": "ORD-2026-001",
        "cliente": {
            "id_cliente": "  CLI-1024  ",
            "nombre": "  Bruno Lezama  ",
            "email": "bruno.lezama@ejemplo.com"
        },
        "items": [
            {
                "sku": "  lap-pro-15  ",
                "precio_unitario": "450.50",
                "cantidad": "2"
            },
            {
                "sku": "mou-rgb-01",
                "precio_unitario": 49.50,
                "cantidad": "1"
            }
        ],
        "descuento_pct": "10"
    }
    """

    orden_valida = gestor.ingestar_desde_json(json_orden_valida)

    if orden_valida:
        print(f"[OK] Orden procesada: {orden_valida.folio}")
        print(f" -> Cliente: {orden_valida.cliente.nombre} ({orden_valida.cliente.id_cliente})")
        print(f" -> SKU normalizado ítem 1: '{orden_valida.items[0].sku}'")
        print(f" -> Tipo de precio_unitario convertido: {type(orden_valida.items[0].precio_unitario).__name__}")
        print(f" -> Tipo de cantidad convertida: {type(orden_valida.items[0].cantidad).__name__}")
        print(f" -> Subtotal ítem 1 (@computed_field): ${orden_valida.items[0].subtotal:,.2f}")
        print(f" -> Total a pagar (@computed_field): ${orden_valida.total_pagar:,.2f}")

    print("\n" + "=" * 70)
    print("2. SERIALIZACIÓN NATIVA A JSON (model_dump_json)")
    print("=" * 70)

    if orden_valida:
        json_salida = gestor.exportar_resumen_json(orden_valida)
        print(json_salida)

    print("\n" + "=" * 70)
    print("3. VERIFICACIÓN DE INMUTABILIDAD (frozen=True)")
    print("=" * 70)

    if orden_valida:
        try:
            orden_valida.descuento_pct = 25.0
        except ValidationError as err:
            print("[CAPTURADO - ORDEN CONGELADA]: No se puede modificar 'descuento_pct'.")
            print(f" -> Detalle: {err.errors()[0]['msg']}")

        try:
            orden_valida.cliente.nombre = "Intento de Cambio"
        except ValidationError as err:
            print("[CAPTURADO - CLIENTE CONGELADO]: No se puede modificar 'cliente.nombre'.")
            print(f" -> Detalle: {err.errors()[0]['msg']}")

    print("\n" + "=" * 70)
    print("4. AUDITORÍA DE ERRORES Y VALIDACIÓN CRUZADA (@model_validator)")
    print("=" * 70)

    # Caso A: ID de cliente mal formateado y correo inválido
    json_cliente_invalido = """
    {
        "folio": "ORD-2026-002",
        "cliente": {
            "id_cliente": "CLI-99",
            "nombre": "Ana",
            "email": "correo-sin-arroba.com"
        },
        "items": [
            {"sku": "TEC-01", "precio_unitario": 600.0, "cantidad": 1}
        ]
    }
    """

    # Caso B: Regla cruzada -> Subtotal de $200.00 (< $500.00) con 15% de descuento
    json_descuento_invalido = """
    {
        "folio": "ORD-2026-003",
        "cliente": {
            "id_cliente": "CLI-2048",
            "nombre": "Carlos Ruiz",
            "email": "carlos@ejemplo.com"
        },
        "items": [
            {"sku": "CAB-USB", "precio_unitario": 100.0, "cantidad": 2}
        ],
        "descuento_pct": 15.0
    }
    """

    # Caso C: Lista de ítems vacía (viola min_length=1)
    json_sin_items = """
    {
        "folio": "ORD-2026-004",
        "cliente": {
            "id_cliente": "CLI-3090",
            "nombre": "Laura Gómez",
            "email": "laura@ejemplo.com"
        },
        "items": []
    }
    """

    for payload in [json_cliente_invalido, json_descuento_invalido, json_sin_items]:
        gestor.ingestar_desde_json(payload)

    print(f"Órdenes válidas en gestor (__len__): {len(gestor)}")
    print(f"Ingresos totales acumulados: ${gestor.ingresos_totales:,.2f}")
    print(f"Payloads rechazados en auditoría: {len(gestor._errores_auditoria)}\n")

    for indice, lista_errores in enumerate(gestor._errores_auditoria, start=1):
        print(f"--- Reporte de Fallo #{indice} ---")
        for error in lista_errores:
            ubicacion = " -> ".join(str(loc) for loc in error["loc"]) or "modelo_completo"
            print(f"  Campo: [{ubicacion}] | Motivo: {error['msg']}")

    print("=" * 70)