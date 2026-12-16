"""
apps/sales/models.py — Vendas e Guias de Entrega
"""
import uuid
from django.db import models
from shared.models import DocumentModel, SyncableModel, TenantAwareModel


class Client(TenantAwareModel):
    """Cliente que compra da fazenda (ex: Talho, Distribuidor)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    nif = models.CharField(max_length=50, blank=True)
    contact_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name

class DeliveryNote(DocumentModel):
    """
    Guia de Entrega Digital. A prova legal de venda.
    Herda de DocumentModel que tem a lógica de assinatura digital.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_uuid = models.UUIDField(unique=True, null=True, blank=True)
    client = models.ForeignKey(Client, on_delete=models.RESTRICT)
    issue_date = models.DateTimeField(auto_now_add=True)
    destination = models.CharField(max_length=255, blank=True, default="")
    signer_name = models.CharField(max_length=150, blank=True, default="")
    synced_at = models.DateTimeField(null=True, blank=True)
    
    # Preços e Totais
    total_weight = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    class Meta:
        ordering = ["-issue_date"]

    def __str__(self):
        return f"Guia {self.number} - {self.client.name}"


class DeliveryNoteItem(TenantAwareModel):
    """
    Cada animal associado a uma Guia de Entrega.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    delivery_note = models.ForeignKey(
        DeliveryNote, 
        on_delete=models.CASCADE,
        related_name="items"
    )
    animal = models.ForeignKey("animals.Animal", on_delete=models.SET_NULL, null=True, blank=True)
    animal_tag = models.CharField(max_length=100, blank=True, default="")
    
    # Dados congelados no momento da venda (para segurança/histórico)
    sale_weight = models.DecimalField(max_digits=8, decimal_places=2, help_text="Peso confirmado na venda")
    price_per_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Prova Visual
    departure_photo_url = models.URLField(
        blank=True, 
        help_text="Foto do animal no momento do embarque (prova de estado)"
    )

    def __str__(self):
        label = self.animal.tag_number if self.animal else (self.animal_tag or "Item")
        return f"{label} na {self.delivery_note.number}"


class MarketLot(SyncableModel):
    """
    Lote de Venda (agrupamento de animais para carrinha/matadouro).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    date = models.DateField()
    status = models.CharField(
        max_length=30,
        default="Planeado",
        help_text="Planeado, Vendido ou Cancelado",
    )
    animal_uuids = models.JSONField(default=list, blank=True)
    price_per_kg = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    buyer = models.CharField(max_length=200, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"Lote {self.name} ({self.status})"
