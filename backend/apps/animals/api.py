import uuid
from typing import List
from ninja import Router
from django.utils import timezone
from .models import Animal, Species, Breed
from .schemas import AnimalInSchema, AnimalOutSchema, SpeciesSchema, BreedSchema
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()

@router.get("/species", response=List[SpeciesSchema], auth=None)
def list_species(request):
    return Species.objects.all()

@router.get("/breeds", response=List[BreedSchema], auth=None)
def list_breeds(request):
    return Breed.objects.all()

@router.post("/sync", response={201: AnimalOutSchema, 200: AnimalOutSchema}, auth=TenantJWTAuth())
def sync_animal(request, payload: AnimalInSchema):
    """
    Cria um animal ou atualiza (sincroniza) baseado no client_uuid.
    Se o brinco (tag_number) já existir no servidor, faz consolidação
    automática (Merge) de forma transparente para evitar erros 500.
    """
    tenant = get_request_tenant(request)
    
    try:
        # Tenta buscar pelo client_uuid original
        animal = Animal.objects.get(client_uuid=payload.client_uuid, tenant=tenant)
    except Animal.DoesNotExist:
        # Prevenção de conflito: se o brinco já existir na base de dados, consolidamos o registo
        animal = Animal.objects.filter(tag_number=payload.tag_number, tenant=tenant).first()
        if not animal:
            # Criação inicial real
            animal = Animal.objects.create(
                client_uuid=payload.client_uuid,
                tenant=tenant,
                tag_number=payload.tag_number,
                breed_id=payload.breed_id,
                name=payload.name,
                color=payload.color,
                gender=payload.gender,
                birth_date=payload.birth_date,
                birth_weight=payload.birth_weight,
                mother_id=payload.mother_id,
                father_id=payload.father_id,
                photo_url=payload.photo_url,
                synced_at=timezone.now(),
            )
            
            if payload.species_name:
                from .models import Species
                species, _ = Species.objects.get_or_create(name=payload.species_name)
                animal.species = species
                
                if payload.breed_name:
                    from .models import Breed
                    breed, _ = Breed.objects.get_or_create(species=species, name=payload.breed_name)
                    animal.breed = breed
                
            animal.qr_code_data = f"agrotrack://animal/{animal.id}"
            animal.save()
            return 201, animal

    # Atualiza os dados consolidados ou existentes
    animal.tag_number = payload.tag_number
    
    if payload.species_name:
        from .models import Species
        species, _ = Species.objects.get_or_create(name=payload.species_name)
        animal.species = species
        
        if payload.breed_name:
            from .models import Breed
            breed, _ = Breed.objects.get_or_create(species=species, name=payload.breed_name)
            animal.breed = breed
    elif payload.species_id is not None:
        animal.species_id = payload.species_id
        
    if payload.breed_name and animal.species:
        from .models import Breed
        breed, _ = Breed.objects.get_or_create(species=animal.species, name=payload.breed_name)
        animal.breed = breed
    elif payload.breed_id is not None:
        animal.breed_id = payload.breed_id
    if payload.name is not None:
        animal.name = payload.name
    if payload.color is not None:
        animal.color = payload.color
    animal.gender = payload.gender
    if payload.birth_date is not None:
        animal.birth_date = payload.birth_date
    if payload.birth_weight is not None:
        animal.birth_weight = payload.birth_weight
    if payload.mother_id is not None:
        animal.mother_id = payload.mother_id
    if payload.father_id is not None:
        animal.father_id = payload.father_id
    if payload.photo_url is not None:
        animal.photo_url = payload.photo_url
    animal.synced_at = timezone.now()
    animal.save()
    return 200, animal

@router.get("", response=List[AnimalOutSchema], auth=TenantJWTAuth())
def list_animals(request):
    """Retorna a lista de animais ativos da fazenda autenticada."""
    tenant = get_request_tenant(request)
    return Animal.objects.filter(
        tenant=tenant, 
        status=Animal.Status.ACTIVE
    ).order_by("-created_at")

@router.delete("/{client_uuid}", response={204: None, 404: dict}, auth=TenantJWTAuth())
def delete_animal(request, client_uuid: uuid.UUID):
    """Remove (ou oculta) um animal do sistema de gestão."""
    tenant = get_request_tenant(request)
        
    try:
        animal = Animal.objects.get(client_uuid=client_uuid, tenant=tenant)
        # Soft delete ou inativação para manter integridade referencial e auditoria
        animal.status = Animal.Status.DEAD
        animal.save()
        return 204, None
    except Animal.DoesNotExist:
        return 404, {"message": "Animal não encontrado"}
