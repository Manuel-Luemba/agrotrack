"""
apps/sales/api.py — Lotes de Venda e Operações Comerciais.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.sales.models import MarketLot
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class MarketLotSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    name: str
    date: date
    status: str = "Planeado"
    animal_uuids: List[str] = []
    price_per_kg: Decimal = Decimal("0")
    buyer: Optional[str] = ""
    notes: Optional[str] = ""


@router.get("/lots", response=List[dict], auth=TenantJWTAuth())
def list_lots(request):
    tenant = get_request_tenant(request)
    lots = MarketLot.objects.filter(tenant=tenant)
    return [
        {
            "client_uuid": str(l.client_uuid),
            "name": l.name,
            "date": l.date.isoformat(),
            "status": l.status,
            "animal_uuids": l.animal_uuids,
            "price_per_kg": float(l.price_per_kg),
            "buyer": l.buyer,
            "notes": l.notes,
            "synced_at": l.synced_at.isoformat() if l.synced_at else None,
        }
        for l in lots
    ]


@router.post("/lots/sync", response=dict, auth=TenantJWTAuth())
def sync_lot(request, payload: MarketLotSyncSchema):
    tenant = get_request_tenant(request)
    lot = None
    if payload.client_uuid:
        lot = MarketLot.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not lot:
        lot = MarketLot.objects.filter(tenant=tenant, name=payload.name, date=payload.date).first()

    now = timezone.now()
    if lot:
        lot.name = payload.name
        lot.date = payload.date
        lot.status = payload.status
        lot.animal_uuids = payload.animal_uuids
        lot.price_per_kg = payload.price_per_kg
        lot.buyer = payload.buyer or ""
        lot.notes = payload.notes or ""
        lot.synced_at = now
        lot.save()
    else:
        lot = MarketLot.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            name=payload.name,
            date=payload.date,
            status=payload.status,
            animal_uuids=payload.animal_uuids,
            price_per_kg=payload.price_per_kg,
            buyer=payload.buyer or "",
            notes=payload.notes or "",
            synced_at=now,
        )

    return {"client_uuid": str(lot.client_uuid), "synced_at": now.isoformat()}
