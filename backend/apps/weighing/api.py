"""
apps/weighing/api.py — Sincronização de Pesagens e ECC.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.animals.models import Animal
from apps.weighing.models import WeightRecord
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class WeightSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    animal_uuid: uuid.UUID
    weight: Decimal
    date: date
    ecc: Optional[int] = None
    notes: Optional[str] = ""


@router.get("", response=List[dict], auth=TenantJWTAuth())
def list_weights(request):
    tenant = get_request_tenant(request)
    records = WeightRecord.objects.filter(tenant=tenant).select_related("animal")
    return [
        {
            "client_uuid": str(r.client_uuid),
            "animal_uuid": str(r.animal.client_uuid),
            "weight": float(r.weight),
            "date": r.date.isoformat(),
            "ecc": r.ecc,
            "notes": r.notes,
            "synced_at": r.synced_at.isoformat() if r.synced_at else None,
        }
        for r in records
    ]


@router.post("/sync", response={200: dict, 404: dict}, auth=TenantJWTAuth())
def sync_weight(request, payload: WeightSyncSchema):
    tenant = get_request_tenant(request)
    animal = Animal.objects.filter(tenant=tenant, client_uuid=payload.animal_uuid).first()
    if not animal:
        return 404, {"detail": "Animal não encontrado no servidor. Sincronize o animal primeiro."}

    rec = None
    if payload.client_uuid:
        rec = WeightRecord.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not rec:
        rec = WeightRecord.objects.filter(
            tenant=tenant, animal=animal, date=payload.date, weight=payload.weight
        ).first()

    now = timezone.now()
    if rec:
        rec.weight = payload.weight
        rec.date = payload.date
        rec.ecc = payload.ecc
        rec.notes = payload.notes or ""
        rec.synced_at = now
        rec.save()
    else:
        rec = WeightRecord.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            animal=animal,
            weight=payload.weight,
            date=payload.date,
            ecc=payload.ecc,
            measured_by=request.auth,
            notes=payload.notes or "",
            synced_at=now,
        )

    return 200, {"client_uuid": str(rec.client_uuid), "synced_at": now.isoformat()}
