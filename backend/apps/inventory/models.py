"""
apps/inventory/models.py — Stock de Insumos (Vacinas, Rações, Medicamentos)
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class InventoryItem(SyncableModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, default="Outros")
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    unit = models.CharField(max_length=30, default="Unidades")
    expiration_date = models.DateField(null=True, blank=True)
    min_quantity = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"
