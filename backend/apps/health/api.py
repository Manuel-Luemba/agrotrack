"""
apps/health/api.py — Sincronização de Registos Sanitários.
"""
import uuid
from datetime import date
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.animals.models import Animal
from apps.health.models import HealthRecord
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class HealthSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    animal_uuid: uuid.UUID
    type: str = "Vacina"
    name: str
    date: date
    dosage: Optional[str] = ""
    batch: Optional[str] = ""
    professional: Optional[str] = ""
    next_dose: Optional[date] = None
    notes: Optional[str] = ""


@router.get("", response=List[dict], auth=TenantJWTAuth())
def list_health(request):
    tenant = get_request_tenant(request)
    records = HealthRecord.objects.filter(tenant=tenant).select_related("animal")
    return [
        {
            "client_uuid": str(r.client_uuid),
            "animal_uuid": str(r.animal.client_uuid),
            "type": r.record_type,
            "name": r.name,
            "date": r.date.isoformat(),
            "dosage": r.dosage,
            "batch": r.batch,
            "professional": r.professional,
            "next_dose": r.next_dose.isoformat() if r.next_dose else None,
            "notes": r.notes,
            "synced_at": r.synced_at.isoformat() if r.synced_at else None,
        }
        for r in records
    ]


@router.post("/sync", response={200: dict, 404: dict}, auth=TenantJWTAuth())
def sync_health(request, payload: HealthSyncSchema):
    tenant = get_request_tenant(request)
    animal = Animal.objects.filter(tenant=tenant, client_uuid=payload.animal_uuid).first()
    if not animal:
        return 404, {"detail": "Animal não encontrado no servidor. Sincronize o animal primeiro."}

    rec = None
    if payload.client_uuid:
        rec = HealthRecord.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not rec:
        rec = HealthRecord.objects.filter(
            tenant=tenant, animal=animal, date=payload.date, name=payload.name
        ).first()

    now = timezone.now()
    if rec:
        rec.record_type = payload.type
        rec.name = payload.name
        rec.date = payload.date
        rec.dosage = payload.dosage or ""
        rec.batch = payload.batch or ""
        rec.professional = payload.professional or ""
        rec.next_dose = payload.next_dose
        rec.notes = payload.notes or ""
        rec.synced_at = now
        rec.save()
    else:
        rec = HealthRecord.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            animal=animal,
            record_type=payload.type,
            name=payload.name,
            date=payload.date,
            dosage=payload.dosage or "",
            batch=payload.batch or "",
            professional=payload.professional or "",
            next_dose=payload.next_dose,
            notes=payload.notes or "",
            synced_at=now,
        )

    return 200, {"client_uuid": str(rec.client_uuid), "synced_at": now.isoformat()}
