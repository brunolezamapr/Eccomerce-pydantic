"""
tests/test_api.py - Suite de 5 pruebas automatizadas para FastAPI + Pydantic v2.
Ejecutar desde la raíz del proyecto con:
    python -m pytest -v
"""

import pytest
from fastapi.testclient import TestClient
from store.api import app, gestor

client = TestClient(app)


@pytest.fixture(autouse=True)
def limpiar_estado_gestor():
    """Limpia el estado en memoria antes y después de cada prueba."""
    gestor._ordenes_procesadas.clear()
    gestor._errores_auditoria.clear()
    yield
    gestor._ordenes_procesadas.clear()
    gestor._errores_auditoria.clear()


def test_1_crear_orden_valida_y_coercion():
    payload = {
        "folio": "ORD-1001",
        "cliente": {
            "id_cliente": "  CLI-1024  ",
            "nombre": "  Bruno Lezama  ",
            "email": "bruno@ejemplo.com",
        },
        "items": [
            {
                "sku": "  lap-pro-15  ",
                "precio_unitario": "500.00",
                "cantidad": "2",
            }
        ],
        "descuento_pct": "10",
    }

    response = client.post("/ordenes", json=payload)
    assert response.status_code == 201

    data = response.json()
    assert data["cliente"]["id_cliente"] == "CLI-1024"
    assert data["items"][0]["sku"] == "LAP-PRO-15"
    assert data["items"][0]["subtotal"] == 1000.0
    assert data["total_pagar"] == 900.0


def test_2_rechazar_descuento_invalido():
    payload_invalido = {
        "folio": "ORD-ERR-01",
        "cliente": {
            "id_cliente": "CLI-3000",
            "nombre": "Carlos Ruiz",
            "email": "carlos@ejemplo.com",
        },
        "items": [{"sku": "CAB-01", "precio_unitario": 100.0, "cantidad": 2}],
        "descuento_pct": 15.0,
    }

    response = client.post("/ordenes", json=payload_invalido)
    assert response.status_code == 422


def test_3_filtrar_y_buscar_ordenes():
    payload = {
        "folio": "ORD-BUSCAR",
        "cliente": {
            "id_cliente": "CLI-4444",
            "nombre": "Laura Lopez",
            "email": "laura@ejemplo.com",
        },
        "items": [{"sku": "TEC-01", "precio_unitario": 600.0, "cantidad": 1}],
    }
    client.post("/ordenes", json=payload)

    resp_filtro = client.get("/ordenes", params={"id_cliente": "CLI-4444", "monto_minimo": 500.0})
    assert resp_filtro.status_code == 200
    assert len(resp_filtro.json()) == 1

    resp_folio = client.get("/ordenes/ord-buscar")
    assert resp_folio.status_code == 200
    assert resp_folio.json()["folio"] == "ORD-BUSCAR"


def test_4_seguridad_api_key_en_metricas():
    resp_sin_key = client.get("/auditoria/metricas")
    assert resp_sin_key.status_code == 403

    resp_ok = client.get("/auditoria/metricas", headers={"X-API-Key": "sk-tienda-2026"})
    assert resp_ok.status_code == 200
    assert "ingresos_totales" in resp_ok.json()


def test_5_persistencia_en_disco(tmp_path):
    archivo_temporal = tmp_path / "test_ordenes.json"

    payload = {
        "folio": "ORD-DISK-01",
        "cliente": {
            "id_cliente": "CLI-5555",
            "nombre": "Pedro Diaz",
            "email": "pedro@ejemplo.com",
        },
        "items": [{"sku": "GPU-01", "precio_unitario": 1200.0, "cantidad": 1}],
    }
    client.post("/ordenes", json=payload)

    gestor.guardar_en_disco(str(archivo_temporal))
    gestor._ordenes_procesadas.clear()
    assert len(gestor) == 0

    gestor.cargar_desde_disco(str(archivo_temporal))
    assert len(gestor) == 1
    assert gestor[0].folio == "ORD-DISK-01"

    def test_6_eliminar_orden_y_404_al_repetir():
        payload = {
        "folio": "ORD-DEL-01",
        "cliente": {
            "id_cliente": "CLI-7777",
            "nombre": "Sofia Mendez",
            "email": "sofia@ejemplo.com",
        },
        "items": [{"sku": "MON-01", "precio_unitario": 700.0, "cantidad": 1}],
        }
        client.post("/ordenes", json=payload)

    # 1. Eliminación exitosa -> 204 No Content
        resp_del = client.delete("/ordenes/ORD-DEL-01")
        assert resp_del.status_code == 204

    # 2. Intentar eliminar de nuevo -> 404 Not Found
        resp_del_rep = client.delete("/ordenes/ORD-DEL-01")
        assert resp_del_rep.status_code == 404


def test_7_paginacion_y_header_middleware():
    for i in range(1, 4):
        client.post(
            "/ordenes",
            json={
                "folio": f"ORD-PAG-0{i}",
                "cliente": {
                    "id_cliente": "CLI-8888",
                    "nombre": "Test Paginacion",
                    "email": "pag@ejemplo.com",
                },
                "items": [{"sku": "ITEM-1", "precio_unitario": 600.0, "cantidad": 1}],
            },
        )

    # Pedir página con skip=1 y limit=1
    resp = client.get("/ordenes", params={"skip": 1, "limit": 1})
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["folio"] == "ORD-PAG-02"

    # Verificar encabezado del middleware HTTP
    assert "X-Process-Time-Ms" in resp.headers