"""
apps/tenants/api.py — Gestão da Fazenda (Tenant) e Pastos/Localizações.
"""
import uuid
from typing import List, Optional
from ninja import Router, Schema

from apps.tenants.models import Location
from shared.auth import TenantJWTAuth, get_request_tenant

router = Router()


class TenantUpdateSchema(Schema):
    name: Optional[str] = None
    nif: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    province: Optional[str] = None


class LocationSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    name: str
    type: str = "Piquete"
    capacity: Optional[int] = None
    status: str = "Ativo"
    notes: Optional[str] = ""


@router.get("/me", response=dict, auth=TenantJWTAuth())
def get_my_farm(request):
    tenant = get_request_tenant(request)
    return {
        "id": str(tenant.id),
        "name": tenant.name,
        "slug": tenant.slug,
        "nif": tenant.nif,
        "phone": tenant.phone,
        "email": tenant.email,
        "address": tenant.address,
        "province": tenant.province,
        "country": tenant.country,
        "plan": tenant.plan,
    }


@router.put("/me", response=dict, auth=TenantJWTAuth())
def update_my_farm(request, payload: TenantUpdateSchema):
    tenant = get_request_tenant(request)
    for field in ["name", "nif", "phone", "email", "address", "province"]:
        val = getattr(payload, field)
        if val is not None:
            setattr(tenant, field, val)
    tenant.save()
    return {"status": "ok", "name": tenant.name}


@router.get("/locations", response=List[dict], auth=TenantJWTAuth())
def list_locations(request):
    tenant = get_request_tenant(request)
    return [
        {
            "client_uuid": str(loc.client_uuid),
            "name": loc.name,
            "type": loc.location_type,
            "capacity": loc.capacity,
            "status": loc.status,
            "notes": loc.notes,
        }
        for loc in Location.objects.filter(tenant=tenant)
    ]


@router.post("/locations/sync", response=dict, auth=TenantJWTAuth())
def sync_location(request, payload: LocationSyncSchema):
    tenant = get_request_tenant(request)
    loc = None
    if payload.client_uuid:
        loc = Location.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
    if not loc:
        loc = Location.objects.filter(tenant=tenant, name=payload.name).first()

    if loc:
        loc.name = payload.name
        loc.location_type = payload.type
        loc.capacity = payload.capacity
        loc.status = payload.status
        loc.notes = payload.notes or ""
        loc.save()
    else:
        loc = Location.objects.create(
            tenant=tenant,
            client_uuid=payload.client_uuid or uuid.uuid4(),
            name=payload.name,
            location_type=payload.type,
            capacity=payload.capacity,
            status=payload.status,
            notes=payload.notes or "",
        )

    return {"client_uuid": str(loc.client_uuid), "name": loc.name, "status": "synced"}
