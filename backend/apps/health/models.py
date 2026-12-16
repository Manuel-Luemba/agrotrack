"""
apps/health/models.py — Registos Sanitários (Vacinas, Tratamentos, Exames)
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class HealthRecord(SyncableModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    animal = models.ForeignKey(
        "animals.Animal",
        on_delete=models.CASCADE,
        related_name="health_records",
    )
    record_type = models.CharField(
        max_length=30,
        default="Vacina",
        help_text="Vacina, Tratamento ou Exame",
    )
    name = models.CharField(max_length=200)
    date = models.DateField()
    dosage = models.CharField(max_length=100, blank=True, default="")
    batch = models.CharField(max_length=100, blank=True, default="")
    professional = models.CharField(max_length=150, blank=True, default="")
    next_dose = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.animal.tag_number} - {self.record_type}: {self.name}"
