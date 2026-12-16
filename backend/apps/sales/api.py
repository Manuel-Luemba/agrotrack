"""
apps/sales/api.py — Lotes de Venda, Clientes e Guias de Entrega com Assinatura Digital.
"""
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional
from django.db import transaction
from django.utils import timezone
from ninja import Router, Schema

from apps.animals.models import Animal
from apps.sales.models import Client, DeliveryNote, DeliveryNoteItem, MarketLot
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


class ClientInSchema(Schema):
    name: str
    nif: Optional[str] = ""
    contact_name: Optional[str] = ""
    phone: Optional[str] = ""
    email: Optional[str] = ""
    address: Optional[str] = ""


class DeliveryNoteItemInSchema(Schema):
    animal_uuid: Optional[str] = None
    animal_tag: str
    sale_weight: Decimal
    price_per_kg: Decimal = Decimal("0")
    total_price: Optional[Decimal] = None


class DeliveryNoteSyncSchema(Schema):
    client_uuid: Optional[uuid.UUID] = None
    number: Optional[str] = None
    client_name: str
    client_nif: Optional[str] = ""
    client_phone: Optional[str] = ""
    destination: Optional[str] = ""
    notes: Optional[str] = ""
    items: List[DeliveryNoteItemInSchema] = []
    is_signed: bool = False
    signer_name: Optional[str] = ""
    signature_data: Optional[str] = ""
    signed_at: Optional[str] = None


class SignDeliverySchema(Schema):
    signature_data: str
    signer_name: str
    notes: Optional[str] = ""


def _generate_delivery_number(tenant) -> str:
    year = timezone.now().year
    prefix = f"GE-{year}-"
    existing_count = DeliveryNote.objects.filter(tenant=tenant, number__startswith=prefix).count()
    seq = existing_count + 1
    while True:
        candidate = f"{prefix}{seq:04d}"
        if not DeliveryNote.objects.filter(number=candidate).exists():
            return candidate
        seq += 1


def _serialize_delivery(note: DeliveryNote) -> dict:
    items = note.items.select_related("animal").all()
    return {
        "id": str(note.id),
        "client_uuid": str(note.client_uuid or note.id),
        "number": note.number,
        "client_id": str(note.client_id),
        "client_name": note.client.name,
        "client_nif": note.client.nif,
        "client_phone": note.client.phone,
        "destination": note.destination,
        "issue_date": note.issue_date.isoformat() if note.issue_date else None,
        "total_weight": float(note.total_weight),
        "total_amount": float(note.total_amount),
        "notes": note.notes,
        "is_signed": note.is_signed,
        "signer_name": note.signer_name,
        "signature_data": note.signature_data,
        "signed_at": note.signed_at.isoformat() if note.signed_at else None,
        "synced_at": note.synced_at.isoformat() if note.synced_at else None,
        "items": [
            {
                "id": str(item.id),
                "animal_uuid": str(item.animal.client_uuid) if item.animal else None,
                "animal_tag": item.animal.tag_number if item.animal else item.animal_tag,
                "sale_weight": float(item.sale_weight),
                "price_per_kg": float(item.price_per_kg or 0),
                "total_price": float(item.total_price or 0),
            }
            for item in items
        ],
    }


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


# ── Clientes (Talhos, Matadouros, Distribuidores) ─────────────

@router.get("/clients", response=List[dict], auth=TenantJWTAuth())
def list_clients(request):
    tenant = get_request_tenant(request)
    clients = Client.objects.filter(tenant=tenant).order_by("name")
    return [
        {
            "id": str(c.id),
            "name": c.name,
            "nif": c.nif,
            "contact_name": c.contact_name,
            "phone": c.phone,
            "email": c.email,
            "address": c.address,
        }
        for c in clients
    ]


@router.post("/clients", response={201: dict}, auth=TenantJWTAuth())
def create_client(request, payload: ClientInSchema):
    tenant = get_request_tenant(request)
    client, _ = Client.objects.update_or_create(
        tenant=tenant,
        name=payload.name.strip(),
        defaults={
            "nif": (payload.nif or "").strip(),
            "contact_name": (payload.contact_name or "").strip(),
            "phone": (payload.phone or "").strip(),
            "email": (payload.email or "").strip(),
            "address": (payload.address or "").strip(),
        },
    )
    return 201, {
        "id": str(client.id),
        "name": client.name,
        "nif": client.nif,
        "contact_name": client.contact_name,
        "phone": client.phone,
        "email": client.email,
        "address": client.address,
    }


# ── Guias de Entrega com Assinatura Digital ───────────────────

@router.get("/deliveries", response=List[dict], auth=TenantJWTAuth())
def list_deliveries(request):
    tenant = get_request_tenant(request)
    notes = (
        DeliveryNote.objects.filter(tenant=tenant)
        .select_related("client")
        .prefetch_related("items__animal")
        .order_by("-issue_date")
    )
    return [_serialize_delivery(n) for n in notes]


@router.post("/deliveries/sync", response={200: dict, 201: dict}, auth=TenantJWTAuth())
def sync_delivery(request, payload: DeliveryNoteSyncSchema):
    tenant = get_request_tenant(request)
    now = timezone.now()

    with transaction.atomic():
        client, _ = Client.objects.get_or_create(
            tenant=tenant,
            name=payload.client_name.strip(),
            defaults={
                "nif": (payload.client_nif or "").strip(),
                "phone": (payload.client_phone or "").strip(),
            },
        )
        if payload.client_nif and not client.nif:
            client.nif = payload.client_nif.strip()
            client.save(update_fields=["nif"])
        if payload.client_phone and not client.phone:
            client.phone = payload.client_phone.strip()
            client.save(update_fields=["phone"])

        note = None
        created = False
        if payload.client_uuid:
            note = DeliveryNote.objects.filter(tenant=tenant, client_uuid=payload.client_uuid).first()
        if not note and payload.number:
            note = DeliveryNote.objects.filter(tenant=tenant, number=payload.number).first()

        parsed_signed_at = None
        if payload.signed_at:
            try:
                parsed_signed_at = datetime.fromisoformat(payload.signed_at.replace("Z", "+00:00"))
            except ValueError:
                parsed_signed_at = now
        elif payload.is_signed:
            parsed_signed_at = now

        if not note:
            number = (payload.number or "").strip()
            if not number or DeliveryNote.objects.filter(number=number).exists():
                number = _generate_delivery_number(tenant)
            note = DeliveryNote.objects.create(
                tenant=tenant,
                client_uuid=payload.client_uuid or uuid.uuid4(),
                number=number,
                client=client,
                destination=(payload.destination or "").strip(),
                notes=(payload.notes or "").strip(),
                is_signed=payload.is_signed,
                signer_name=(payload.signer_name or "").strip(),
                signature_data=payload.signature_data or "",
                signed_at=parsed_signed_at,
                synced_at=now,
            )
            created = True
        else:
            note.client = client
            note.destination = (payload.destination or "").strip()
            note.notes = (payload.notes or "").strip()
            if payload.is_signed and payload.signature_data:
                note.is_signed = True
                note.signer_name = (payload.signer_name or "").strip()
                note.signature_data = payload.signature_data
                note.signed_at = parsed_signed_at or note.signed_at or now
            note.synced_at = now
            note.save()

        # Recriar itens se enviados
        if payload.items:
            note.items.all().delete()
            total_weight = Decimal("0")
            total_amount = Decimal("0")
            for item_in in payload.items:
                animal_obj = None
                if item_in.animal_uuid:
                    try:
                        animal_obj = Animal.objects.filter(
                            tenant=tenant, client_uuid=uuid.UUID(item_in.animal_uuid)
                        ).first()
                    except ValueError:
                        animal_obj = None
                if not animal_obj and item_in.animal_tag:
                    animal_obj = Animal.objects.filter(
                        tenant=tenant, tag_number=item_in.animal_tag
                    ).first()

                item_total = (
                    item_in.total_price
                    if item_in.total_price is not None
                    else item_in.sale_weight * item_in.price_per_kg
                )
                DeliveryNoteItem.objects.create(
                    tenant=tenant,
                    delivery_note=note,
                    animal=animal_obj,
                    animal_tag=item_in.animal_tag,
                    sale_weight=item_in.sale_weight,
                    price_per_kg=item_in.price_per_kg,
                    total_price=item_total,
                )
                total_weight += item_in.sale_weight
                total_amount += item_total

            note.total_weight = total_weight
            note.total_amount = total_amount
            note.save(update_fields=["total_weight", "total_amount"])

    return (201 if created else 200), _serialize_delivery(note)


@router.post("/deliveries/{delivery_uuid}/sign", response={200: dict, 400: dict, 404: dict}, auth=TenantJWTAuth())
def sign_delivery(request, delivery_uuid: uuid.UUID, payload: SignDeliverySchema):
    tenant = get_request_tenant(request)
    note = (
        DeliveryNote.objects.filter(tenant=tenant, client_uuid=delivery_uuid).first()
        or DeliveryNote.objects.filter(tenant=tenant, id=delivery_uuid).first()
    )
    if not note:
        return 404, {"detail": "Guia de entrega não encontrada."}
    if not payload.signature_data or not payload.signature_data.startswith("data:image/"):
        return 400, {"detail": "Assinatura digital inválida. Desenhe a assinatura no ecrã."}
    if not payload.signer_name.strip():
        return 400, {"detail": "Indique o nome do receptor que está a assinar."}

    now = timezone.now()
    note.signature_data = payload.signature_data
    note.signer_name = payload.signer_name.strip()
    note.is_signed = True
    note.signed_at = now
    note.synced_at = now
    if payload.notes:
        note.notes = payload.notes.strip()
    note.save()
    return 200, _serialize_delivery(note)


@router.delete("/deliveries/{delivery_uuid}", response={204: None, 400: dict, 404: dict}, auth=TenantJWTAuth())
def delete_delivery(request, delivery_uuid: uuid.UUID):
    tenant = get_request_tenant(request)
    note = (
        DeliveryNote.objects.filter(tenant=tenant, client_uuid=delivery_uuid).first()
        or DeliveryNote.objects.filter(tenant=tenant, id=delivery_uuid).first()
    )
    if not note:
        return 404, {"detail": "Guia de entrega não encontrada."}
    if note.is_signed:
        return 400, {"detail": "Não é possível eliminar uma guia já assinada (prova legal imutável)."}
    note.delete()
    return 204, None
