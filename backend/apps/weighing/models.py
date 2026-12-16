"""
apps/weighing/models.py — Controlo de Pesos e Crescimento
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class WeightRecord(SyncableModel):
    """
    Registo de peso de um animal.
    Herda de SyncableModel para suportar inserção offline no campo.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    animal = models.ForeignKey(
        "animals.Animal", 
        on_delete=models.CASCADE, 
        related_name="weight_records"
    )
    date = models.DateField(help_text="Data da pesagem")
    weight = models.DecimalField(max_digits=8, decimal_places=2, help_text="Peso em kg")
    ecc = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Escore de Condição Corporal (1 a 5)",
    )
    
    # Audit tracking para saber quem pesou (mesmo offline)
    measured_by = models.ForeignKey(
        "authentication.User", 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.animal.tag_number} - {self.weight}kg em {self.date}"
