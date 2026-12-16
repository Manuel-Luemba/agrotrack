import uuid
from datetime import date
from decimal import Decimal
from typing import Optional
from ninja import Schema, ModelSchema
from .models import Animal

class AnimalInSchema(Schema):
    """
    Schema de entrada para criar um animal.
    Recebe o client_uuid do frontend para suportar Offline-First.
    """
    client_uuid: uuid.UUID
    tag_number: str
    species_id: Optional[int] = None
    species_name: Optional[str] = None
    breed_id: Optional[int] = None
    breed_name: Optional[str] = None
    name: Optional[str] = ""
    color: Optional[str] = ""
    gender: str
    birth_date: Optional[date] = None
    birth_weight: Optional[Decimal] = None
    mother_id: Optional[uuid.UUID] = None
    father_id: Optional[uuid.UUID] = None
    photo_url: Optional[str] = ""

class AnimalOutSchema(ModelSchema):
    """
    Schema de saída que formata os dados do Animal para enviar ao frontend.
    """
    class Meta:
        model = Animal
        fields = [
            "id", 
            "client_uuid", 
            "tag_number", 
            "qr_code_data", 
            "name", 
            "color", 
            "gender", 
            "birth_date", 
            "birth_weight", 
            "status", 
            "photo_url", 
            "synced_at"
        ]

class SpeciesSchema(Schema):
    id: int
    name: str

class BreedSchema(Schema):
    id: int
    name: str
    species_id: int
