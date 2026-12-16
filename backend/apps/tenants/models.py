"""
apps/tenants/models.py — Gestão de Tenants (Fazendas/Clientes SaaS)
"""
import uuid
from django.db import models


class Tenant(models.Model):
    """
    Representa uma empresa cliente do SaaS (uma fazenda ou grupo de fazendas).

    Cada utilizador pertence a um tenant.
    Cada registo de dados pertence a um tenant.
    Isolamento garantido via TenantMiddleware + TenantAwareModel.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, help_text="Nome da fazenda/empresa")
    slug = models.SlugField(unique=True, help_text="Identificador único (ex: fazenda-do-sol)")
    nif = models.CharField(max_length=20, blank=True, help_text="NIF fiscal")
    logo_url = models.URLField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    province = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="Angola")

    # Plano SaaS
    class Plan(models.TextChoices):
        STARTER = "starter", "Starter (até 100 animais)"
        PROFESSIONAL = "professional", "Profissional (até 500 animais)"
        ENTERPRISE = "enterprise", "Enterprise (ilimitado)"
        BUTCHER = "butcher", "Talho (apenas vendas)"

    plan = models.CharField(max_length=20, choices=Plan.choices, default=Plan.STARTER)
    plan_expires_at = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Fazenda"
        verbose_name_plural = "Fazendas"

    def __str__(self):
        return self.name

    @property
    def animal_limit(self) -> int | None:
        """Retorna o limite de animais por plano (None = ilimitado)."""
        limits = {
            self.Plan.STARTER: 100,
            self.Plan.PROFESSIONAL: 500,
            self.Plan.ENTERPRISE: None,
            self.Plan.BUTCHER: 0,
        }
        return limits.get(self.plan)


class Location(models.Model):
    """
    Piquetes, Currais, Maternidades e áreas da fazenda.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_uuid = models.UUIDField(unique=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="locations",
        db_index=True,
    )
    name = models.CharField(max_length=150)
    location_type = models.CharField(max_length=50, default="Piquete")
    capacity = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=30, default="Ativo")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.location_type})"
