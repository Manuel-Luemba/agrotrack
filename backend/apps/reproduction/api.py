"""
apps/reproduction/api.py — Sincronização de Registos Reprodutivos.
"""
import uuid
from datetime import date
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.animals.models import Animal
from apps.reproduction.models import ReproductionRecord
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class ReproductionSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    animal_uuid: uuid.UUID
    partner_tag: Optional[str] = ""
    type: str = "Cobrição Natural"
    date: date
    status: str = "Pendente"
    expected_birth_date: Optional[date] = None
    notes: Optional[str] = ""


@router.get("", response=List[dict], auth=TenantJWTAuth())
def list_reproduction(request):
    tenant = get_request_tenant(request)
    records = ReproductionRecord.objects.filter(tenant=tenant).select_related("animal")
    return [
        {
            "client_uuid": str(r.client_uuid),
            "animal_uuid": str(r.animal.client_uuid),
            "partner_tag": r.partner_tag,
            "type": r.record_type,
            "date": r.date.isoformat(),
            "status": r.status,
            "expected_birth_date": r.expected_birth_date.isoformat() if r.expected_birth_date else None,
            "notes": r.notes,
            "synced_at": r.synced_at.isoformat() if r.synced_at else None,
        }
        for r in records
    ]


@router.post("/sync", response={200: dict, 404: dict}, auth=TenantJWTAuth())
def sync_reproduction(request, payload: ReproductionSyncSchema):
    tenant = get_request_tenant(request)
    animal = Animal.objects.filter(tenant=tenant, client_uuid=payload.animal_uuid).first()
    if not animal:
        return 404, {"detail": "Animal não encontrado no servidor. Sincronize o animal primeiro."}

    rec = None
    if payload.client_uuid:
        rec = ReproductionRecord.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not rec:
        rec = ReproductionRecord.objects.filter(
            tenant=tenant, animal=animal, date=payload.date, record_type=payload.type
        ).first()

    now = timezone.now()
    if rec:
        rec.partner_tag = payload.partner_tag or ""
        rec.record_type = payload.type
        rec.date = payload.date
        rec.status = payload.status
        rec.expected_birth_date = payload.expected_birth_date
        rec.notes = payload.notes or ""
        rec.synced_at = now
        rec.save()
    else:
        rec = ReproductionRecord.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            animal=animal,
            partner_tag=payload.partner_tag or "",
            record_type=payload.type,
            date=payload.date,
            status=payload.status,
            expected_birth_date=payload.expected_birth_date,
            notes=payload.notes or "",
            synced_at=now,
        )

    return 200, {"client_uuid": str(rec.client_uuid), "synced_at": now.isoformat()}
