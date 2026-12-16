"""
apps/animals/models.py — Gestão de Animais e Rastreabilidade
"""
import uuid
from django.db import models
from shared.models import SyncableModel


class Species(models.Model):
    """Bovino, Suíno, Caprino, etc. (Partilhado por todo o sistema ou por tenant)"""
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name

class Breed(models.Model):
    """Raça do animal (ex: Angus, Nelore)"""
    species = models.ForeignKey(Species, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.name} ({self.species.name})"

class Animal(SyncableModel):
    """
    O núcleo do sistema. Cada animal tem um ID único e rastreável.
    Herda de SyncableModel para suportar criação offline no telemóvel.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Identificação
    tag_number = models.CharField(
        max_length=50, 
        unique=True,
        help_text="Número do brinco ou identificador visual (ex: ANG-2026-00847)"
    )
    qr_code_data = models.TextField(
        blank=True,
        help_text="Dados encriptados ou URL pública de validação para o QR Code"
    )
    
    # Características
    species = models.ForeignKey(Species, on_delete=models.RESTRICT, null=True, blank=True)
    breed = models.ForeignKey(Breed, on_delete=models.RESTRICT, null=True, blank=True)
    name = models.CharField(max_length=100, blank=True, help_text="Nome opcional")
    color = models.CharField(max_length=50, blank=True)
    
    class Gender(models.TextChoices):
        MALE = "M", "Macho"
        FEMALE = "F", "Fêmea"
    gender = models.CharField(max_length=1, choices=Gender.choices)

    # Rastreabilidade
    birth_date = models.DateField(null=True, blank=True)
    birth_weight = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Peso ao nascer em kg")
    mother = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children_mother")
    father = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children_father")
    
    # Estado Actual
    class Status(models.TextChoices):
        ACTIVE = "active", "Activo (Na Fazenda)"
        SOLD = "sold", "Vendido"
        DEAD = "dead", "Morto"
        MISSING = "missing", "Desaparecido"
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    
    # Fotografias (prova legal)
    photo_url = models.URLField(blank=True, help_text="Foto de perfil do animal")
    
    def __str__(self):
        return f"{self.tag_number} ({self.get_gender_display()})"
