"""
apps/finances/models.py — Gestão Financeira da Fazenda (Receitas e Despesas)
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class FinancialTransaction(SyncableModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction_type = models.CharField(
        max_length=20,
        default="Despesa",
        help_text="Receita ou Despesa",
    )
    category = models.CharField(max_length=100, default="Outros")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    date = models.DateField()
    description = models.CharField(max_length=255, blank=True, default="")
    related_entity = models.CharField(max_length=150, blank=True, default="")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} AOA ({self.category})"
