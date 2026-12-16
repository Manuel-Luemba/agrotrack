"""
apps/finances/api.py — Sincronização de Transações Financeiras.
"""
import uuid
from datetime import date
from decimal import Decimal
from typing import List, Optional
from django.utils import timezone
from ninja import Router, Schema

from apps.finances.models import FinancialTransaction
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class FinanceSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    type: str = "Despesa"
    category: str = "Outros"
    amount: Decimal
    date: date
    description: Optional[str] = ""
    related_entity: Optional[str] = ""


@router.get("", response=List[dict], auth=TenantJWTAuth())
def list_transactions(request):
    tenant = get_request_tenant(request)
    records = FinancialTransaction.objects.filter(tenant=tenant)
    return [
        {
            "client_uuid": str(r.client_uuid),
            "type": r.transaction_type,
            "category": r.category,
            "amount": float(r.amount),
            "date": r.date.isoformat(),
            "description": r.description,
            "related_entity": r.related_entity,
            "synced_at": r.synced_at.isoformat() if r.synced_at else None,
        }
        for r in records
    ]


@router.post("/sync", response=dict, auth=TenantJWTAuth())
def sync_transaction(request, payload: FinanceSyncSchema):
    tenant = get_request_tenant(request)
    rec = None
    if payload.client_uuid:
        rec = FinancialTransaction.objects.filter(
            tenant=tenant, client_uuid=payload.client_uuid
        ).first()

    now = timezone.now()
    if rec:
        rec.transaction_type = payload.type
        rec.category = payload.category
        rec.amount = payload.amount
        rec.date = payload.date
        rec.description = payload.description or ""
        rec.related_entity = payload.related_entity or ""
        rec.synced_at = now
        rec.save()
    else:
        rec = FinancialTransaction.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            transaction_type=payload.type,
            category=payload.category,
            amount=payload.amount,
            date=payload.date,
            description=payload.description or "",
            related_entity=payload.related_entity or "",
            synced_at=now,
        )

    return {"client_uuid": str(rec.client_uuid), "synced_at": now.isoformat()}
