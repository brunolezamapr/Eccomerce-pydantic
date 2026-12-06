from datetime import datetime
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    EmailStr,
    field_validator,
    computed_field,
    model_validator,
)
from typing import Literal

class Cliente(BaseModel):
    model_config = ConfigDict(frozen=True, str_strip_whitespace=True)

    id_cliente: str = Field(pattern=r"^CLI-\d{4}$")
    nombre: str = Field(min_length=2, max_length=60)
    email: EmailStr


class ItemOrden(BaseModel):
    model_config = ConfigDict(frozen=True)

    sku: str = Field(min_length=3)
    precio_unitario: float = Field(gt=0.0)
    cantidad: int = Field(ge=1, le=100)

    @field_validator("sku")
    @classmethod
    def sku_normalizado(cls, value: str) -> str:
        return value.strip().upper()

    @computed_field
    @property
    def subtotal(self) -> float:
        return round(self.precio_unitario * self.cantidad, 2)


class OrdenCompra(BaseModel):
    model_config = ConfigDict(frozen=True)

    folio: str
    cliente: Cliente
    items: list[ItemOrden] = Field(min_length=1)
    descuento_pct: float = Field(default=0.0, ge=0.0, le=50.0)
    fecha_creacion: datetime = Field(default_factory=datetime.now)

    @model_validator(mode="after")
    def validar_descuento_minimo(self) -> "OrdenCompra":
        subtotal_bruto = sum(item.subtotal for item in self.items)
        if subtotal_bruto < 500.0 and self.descuento_pct > 0.0:
            raise ValueError(
                f"No se permite descuento ({self.descuento_pct}%) en órdenes menores a $500.00 "
                f"(subtotal actual: ${subtotal_bruto:.2f})."
            )
        return self

    @computed_field
    @property
    def total_pagar(self) -> float:
        subtotal_bruto = sum(item.subtotal for item in self.items)
        return round(subtotal_bruto * (1 - self.descuento_pct / 100), 2)

