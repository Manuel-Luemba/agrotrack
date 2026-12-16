"""
apps/authentication/api.py — Login JWT, Registo de Fazenda (Multi-Tenant) e Perfil.
"""
import re
from typing import Optional
from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from django.utils.text import slugify
from ninja import Router, Schema
from ninja_jwt.tokens import RefreshToken

from apps.tenants.models import Tenant
from shared.auth import TenantJWTAuth

User = get_user_model()
router = Router()


class LoginSchema(Schema):
    username: str  # Aceita username ou email
    password: str


class RegisterFarmSchema(Schema):
    farm_name: str
    province: Optional[str] = ""
    phone: Optional[str] = ""
    owner_name: str
    email: str
    username: Optional[str] = None
    password: str


class RefreshSchema(Schema):
    refresh: str


def _build_auth_payload(user: User, tenant: Tenant) -> dict:
    refresh = RefreshToken.for_user(user)
    refresh["tenant_id"] = str(tenant.id)
    refresh["role"] = user.role
    access = refresh.access_token
    access["tenant_id"] = str(tenant.id)
    access["role"] = user.role

    return {
        "access": str(access),
        "refresh": str(refresh),
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "phone": user.phone,
        },
        "tenant": {
            "id": str(tenant.id),
            "name": tenant.name,
            "slug": tenant.slug,
            "province": tenant.province,
            "plan": tenant.plan,
            "phone": tenant.phone,
        },
    }


@router.post("/login", response={200: dict, 401: dict}, auth=None)
def login(request, payload: LoginSchema):
    identifier = payload.username.strip()
    user_obj = (
        User.objects.select_related("tenant")
        .filter(email__iexact=identifier)
        .first()
        or User.objects.select_related("tenant")
        .filter(username__iexact=identifier)
        .first()
    )

    if not user_obj:
        return 401, {"detail": "Credenciais inválidas. Verifique o utilizador/email e a palavra-passe."}

    user = authenticate(request, username=user_obj.username, password=payload.password)
    if not user or not user.is_active:
        return 401, {"detail": "Credenciais inválidas. Verifique o utilizador/email e a palavra-passe."}

    tenant = user.tenant
    if not tenant:
        tenant, _ = Tenant.objects.get_or_create(
            slug="fazenda-principal",
            defaults={"name": "Fazenda Principal", "is_active": True},
        )
        user.tenant = tenant
        user.save(update_fields=["tenant"])

    if not tenant.is_active:
        return 401, {"detail": "A conta desta fazenda está temporariamente suspensa."}

    return 200, _build_auth_payload(user, tenant)


@router.post("/register", response={201: dict, 400: dict}, auth=None)
def register_farm(request, payload: RegisterFarmSchema):
    email = payload.email.strip().lower()
    if not email or "@" not in email:
        return 400, {"detail": "Indique um endereço de email válido."}
    if len(payload.password) < 6:
        return 400, {"detail": "A palavra-passe deve ter pelo menos 6 caracteres."}

    username = (payload.username or email.split("@")[0]).strip().lower()
    username = re.sub(r"[^a-z0-9._-]", "", username) or "gestor"

    if User.objects.filter(email__iexact=email).exists():
        return 400, {"detail": "Já existe uma conta registada com este email."}

    base_username = username
    counter = 1
    while User.objects.filter(username__iexact=username).exists():
        username = f"{base_username}{counter}"
        counter += 1

    base_slug = slugify(payload.farm_name) or "fazenda"
    slug = base_slug
    slug_counter = 1
    while Tenant.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{slug_counter}"
        slug_counter += 1

    name_parts = payload.owner_name.strip().split(" ", 1)
    first_name = name_parts[0]
    last_name = name_parts[1] if len(name_parts) > 1 else ""

    with transaction.atomic():
        tenant = Tenant.objects.create(
            name=payload.farm_name.strip(),
            slug=slug,
            province=(payload.province or "").strip(),
            phone=(payload.phone or "").strip(),
            email=email,
            is_active=True,
        )
        user = User.objects.create_user(
            username=username,
            email=email,
            password=payload.password,
            first_name=first_name,
            last_name=last_name,
            tenant=tenant,
            role=User.Role.OWNER,
            phone=(payload.phone or "").strip(),
        )

    return 201, _build_auth_payload(user, tenant)


@router.post("/refresh", response={200: dict, 401: dict}, auth=None)
def refresh_token(request, payload: RefreshSchema):
    try:
        refresh = RefreshToken(payload.refresh)
        access = refresh.access_token
        if "tenant_id" in refresh:
            access["tenant_id"] = refresh["tenant_id"]
        if "role" in refresh:
            access["role"] = refresh["role"]
        return 200, {"access": str(access)}
    except Exception:
        return 401, {"detail": "Sessão expirada. Faça login novamente."}


@router.get("/me", response=dict, auth=TenantJWTAuth())
def me(request):
    user = request.auth
    tenant = request.tenant
    return {
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "phone": user.phone,
        },
        "tenant": {
            "id": str(tenant.id),
            "name": tenant.name,
            "slug": tenant.slug,
            "province": tenant.province,
            "plan": tenant.plan,
            "phone": tenant.phone,
        },
    }
