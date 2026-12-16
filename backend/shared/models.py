"""
shared/models.py — Modelos base para todo o sistema AgroTrack.

Toda a tabela do sistema herda de TenantAwareModel para garantir
isolamento de dados entre fazendas (tenants).
"""
import uuid
from django.db import models
from simple_history.models import HistoricalRecords


class TenantAwareModel(models.Model):
    """
    Base para todos os modelos do sistema.

    Garante que cada registo pertence a uma fazenda específica (tenant).
    O TenantMiddleware injeta automaticamente o tenant nas queries — 
    nenhum developer precisa de filtrar manualmente por tenant.
    """
    tenant = models.ForeignKey(
        "tenants.Tenant",
        on_delete=models.CASCADE,
        related_name="+",
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Registo de quem criou/editou cada registo (auditoria)
    history = HistoricalRecords(inherit=True)

    class Meta:
        abstract = True


class SyncableModel(TenantAwareModel):
    """
    Extensão para modelos que suportam offline-first sync (PWA).

    client_uuid: gerado no browser antes de enviar ao servidor.
                 Garante idempotência — o servidor rejeita duplicados
                 sem erro, simplesmente ignora o segundo envio.

    synced_at:   quando o servidor confirmou a sincronização.
    sync_device: identificador do dispositivo que criou o registo offline.
    """
    client_uuid = models.UUIDField(
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text="UUID gerado no cliente para suporte offline-first"
    )
    synced_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp da sincronização com o servidor"
    )
    sync_device = models.CharField(
        max_length=100,
        blank=True,
        help_text="Identificador do dispositivo de origem"
    )

    class Meta:
        abstract = True


class DocumentModel(TenantAwareModel):
    """
    Base para documentos legais: Guias de Entrega e Guias de Recepção.

    number: número sequencial por tenant (ex: GE-2026-0042)
    pdf_url: link para o PDF gerado e guardado no S3
    signed_at: quando o receptor assinou digitalmente
    signature_data: assinatura em base64 (canvas do telemóvel)
    """
    number = models.CharField(max_length=30, unique=True)
    notes = models.TextField(blank=True)
    pdf_url = models.URLField(blank=True)
    signed_at = models.DateTimeField(null=True, blank=True)
    signature_data = models.TextField(
        blank=True,
        help_text="Assinatura digital em base64 (PNG do canvas)"
    )
    is_signed = models.BooleanField(default=False)

    class Meta:
        abstract = True
