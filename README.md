# 🛒 API Pipeline de Órdenes E-Commerce (FastAPI + Pydantic v2)

API RESTful modular para ingestión, validación estricta de reglas de negocio, persistencia JSON y auditoría de órdenes de compra.

## 🛠️ Stack Tecnológico
* **Python 3.13+**
* **FastAPI** (Inyección de dependencias `Depends`, `Query`, `lifespan`, Middleware HTTP)
* **Pydantic v2** (`frozen=True`, `@field_validator`, `@model_validator`, `@computed_field`, `TypeAdapter`)
* **Pytest & TestClient** (Pruebas de integración automatizadas)

## 📂 Estructura del Proyecto
```text
ecommerce_project/
├── store/
│   ├── __init__.py
│   ├── modelos.py        # Modelos inmutables y reglas de negocio (Pydantic v2)
│   ├── procesador.py     # GestorOrdenes + persistencia binaria con TypeAdapter
│   ├── seguridad.py      # Autenticación por encabezado X-API-KEY
│   ├── middleware.py     # Medición de latencia por petición (X-Process-Time-Ms)
│   └── api.py            # Endpoints REST, paginación y ciclo de vida lifespan
├── tests/
│   ├── __init__.py
│   └── test_api.py       # Suite de pruebas automatizadas con pytest
├── .gitignore
├── requirements.txt
└── README.md