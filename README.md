# 🛒 E-Commerce Order Pipeline API (v3.0 - SQLModel & SQLite)

API RESTful modular desarrollada en Python con **FastAPI**, **Pydantic v2** y **SQLModel (SQLAlchemy + SQLite)** para la validación, procesamiento, persistencia relacional y auditoría de órdenes de compra en comercio electrónico.

## 📌 Características Técnicas

- **Persistencia Relacional (`SQLModel` + `SQLite`):** Esquema normalizado en tres tablas (`ClienteDB`, `OrdenCompraDB`, `ItemOrdenDB`) con llaves primarias autogeneradas, índices únicos (`folio`, `codigo_cliente`), relaciones bidireccionales (`Relationship` / `back_populates`) y eliminación en cascada (`cascade_delete=True`).
- **Validación de Negocio Estricta (`Pydantic v2`):**
  - Verificación de formatos con expresiones regulares (`^CLI-\d{4}$`).
  - Normalización automática de SKUs y folios a mayúsculas.
  - Regla de negocio transversal (`@model_validator`): prohíbe aplicar descuentos en órdenes cuyo subtotal bruto sea inferior a `$500.00`.
  - Cálculo dinámico de subtotales y monto total a pagar (`@computed_field`).
  - Manejo de fechas conscientes de zona horaria (`timezone.utc`).
- **Inyección de Dependencias (`Depends`):** Gestión aislada del ciclo de vida de sesiones de base de datos por petición HTTP (`get_session` $\rightarrow$ `get_gestor`).
- **Seguridad y Observabilidad:**
  - Autenticación mediante cabecera `X-API-Key` para rutas administrativas (`/auditoria/metricas`).
  - Middleware HTTP personalizado para medir el tiempo de respuesta de cada solicitud.
- **Pruebas de Integración Aisladas (`pytest`):** Suite automatizada sobre una base de datos SQLite en memoria (`StaticPool`) mediante `app.dependency_overrides` sin afectar la base de datos de desarrollo.

## 📁 Arquitectura del Proyecto

```text
ecommerce_project/
│
├── .gitignore
├── README.md
├── requirements.txt
│
├── store/
│   ├── __init__.py
│   ├── database.py      # Configuración del engine SQLite, creación de tablas y get_session
│   ├── modelos.py       # Esquemas Pydantic (entrada/salida) y modelos relacionales (*DB)
│   ├── procesador.py    # Capa CRUD y consultas SQL con Session (GestorOrdenes)
│   ├── seguridad.py     # Dependencia de validación por API Key
│   ├── middleware.py    # Middleware de medición de latencia HTTP
│   └── api.py           # Endpoints FastAPI e inyección de dependencias
│
└── tests/
    └── test_api.py      # Pruebas de integración aisladas con SQLite en memoria
```

## 🚀 Instalación y Ejecución

1. **Activar el entorno virtual e instalar dependencias:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install fastapi[standard] sqlmodel pytest httpx
   ```

2. **Levantar el servidor de desarrollo:**
   ```bash
   python -m fastapi dev store/api.py
   ```
   La documentación interactiva estará disponible en `http://127.0.0.1:8000/docs`.

3. **Ejecutar la suite de pruebas:**
   ```bash
   pytest -v
   ```

## 🔗 Endpoints Principales

| Método | Ruta | Descripción | Autenticación |
| :--- | :--- | :--- | :--- |
| `POST` | `/ordenes` | Valida y registra una nueva orden con cliente e ítems en SQLite (`201 Created` / `409 Conflict`). | Pública |
| `GET` | `/ordenes` | Lista órdenes con filtros opcionales (`id_cliente`, `monto_minimo`) y paginación (`skip`, `limit`). | Pública |
| `GET` | `/ordenes/{folio}` | Consulta una orden específica por su folio (`200 OK` / `404 Not Found`). | Pública |
| `DELETE` | `/ordenes/{folio}` | Elimina una orden y sus ítems asociados en cascada (`204 No Content`). | Pública |
| `GET` | `/auditoria/metricas` | Devuelve el total de órdenes válidas y los ingresos acumulados. | Cabecera `X-API-Key` |