"""
apps/inventory/api.py — Sincronização de Stock / Inventário.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.inventory.models import InventoryItem
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class InventorySyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    name: str
    category: str = "Outros"
    quantity: Decimal
    unit: str = "Unidades"
    expiration_date: Optional[date] = None
    min_quantity: Optional[Decimal] = None


@router.get("", response=List[dict], auth=TenantJWTAuth())
def list_inventory(request):
    tenant = get_request_tenant(request)
    items = InventoryItem.objects.filter(tenant=tenant)
    return [
        {
            "client_uuid": str(i.client_uuid),
            "name": i.name,
            "category": i.category,
            "quantity": float(i.quantity),
            "unit": i.unit,
            "expiration_date": i.expiration_date.isoformat() if i.expiration_date else None,
            "min_quantity": float(i.min_quantity) if i.min_quantity is not None else None,
            "synced_at": i.synced_at.isoformat() if i.synced_at else None,
        }
        for i in items
    ]


@router.post("/sync", response=dict, auth=TenantJWTAuth())
def sync_inventory(request, payload: InventorySyncSchema):
    tenant = get_request_tenant(request)
    item = None
    if payload.client_uuid:
        item = InventoryItem.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not item:
        item = InventoryItem.objects.filter(tenant=tenant, name=payload.name).first()

    now = timezone.now()
    if item:
        item.name = payload.name
        item.category = payload.category
        item.quantity = payload.quantity
        item.unit = payload.unit
        item.expiration_date = payload.expiration_date
        item.min_quantity = payload.min_quantity
        item.synced_at = now
        item.save()
    else:
        item = InventoryItem.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            name=payload.name,
            category=payload.category,
            quantity=payload.quantity,
            unit=payload.unit,
            expiration_date=payload.expiration_date,
            min_quantity=payload.min_quantity,
            synced_at=now,
        )

    return {"client_uuid": str(item.client_uuid), "synced_at": now.isoformat()}
