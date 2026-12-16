"""
apps/reproduction/models.py — Controlo Reprodutivo (Cobrição, IA, Partos)
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class ReproductionRecord(SyncableModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    animal = models.ForeignKey(
        "animals.Animal",
        on_delete=models.CASCADE,
        related_name="reproduction_records",
    )
    partner_tag = models.CharField(max_length=100, blank=True, default="")
    record_type = models.CharField(
        max_length=50,
        default="Cobrição Natural",
        help_text="Cobrição Natural, Inseminação Artificial, Transferência de Embrião",
    )
    date = models.DateField()
    status = models.CharField(
        max_length=30,
        default="Pendente",
        help_text="Pendente, Prenha, Vazia, Aborto",
    )
    expected_birth_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.animal.tag_number} - {self.record_type} ({self.status})"
