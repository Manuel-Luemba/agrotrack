"""
apps/authentication/models.py — Autenticação e Utilizadores
"""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Utilizador do sistema. Pode ser o dono da fazenda, um gerente,
    ou um trabalhador de campo.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Cada utilizador pertence a uma e apenas uma fazenda
    tenant = models.ForeignKey(
        "tenants.Tenant",
        on_delete=models.CASCADE,
        related_name="users",
        null=True,  # Null apenas para superusers (admin do SaaS)
        blank=True
    )

    class Role(models.TextChoices):
        OWNER = "owner", "Proprietário"
        MANAGER = "manager", "Gerente"
        VET = "vet", "Veterinário"
        WORKER = "worker", "Trabalhador de Campo"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.WORKER)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
