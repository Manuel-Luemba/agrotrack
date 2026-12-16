"""
shared/auth.py — Autenticação JWT com isolamento Multi-Tenant para Django Ninja.
"""
from ninja.security import HttpBearer
from ninja_jwt.tokens import AccessToken
from django.contrib.auth import get_user_model
from apps.tenants.models import Tenant

User = get_user_model()


class TenantJWTAuth(HttpBearer):
    """
    Valida o Bearer JWT, carrega o utilizador e injeta `request.tenant`.
    """

    def authenticate(self, request, token: str):
        try:
            access = AccessToken(token)
            user_id = access.get("user_id")
            tenant_id = access.get("tenant_id")

            user = User.objects.select_related("tenant").get(id=user_id, is_active=True)
            tenant = user.tenant
            if not tenant and tenant_id:
                tenant = Tenant.objects.filter(id=tenant_id, is_active=True).first()
            if not tenant or not tenant.is_active:
                return None

            request.tenant = tenant
            request.jwt_user = user
            return user
        except Exception:
            return None


def get_request_tenant(request) -> Tenant:
    """
    Devolve o tenant autenticado no request.
    """
    tenant = getattr(request, "tenant", None)
    if tenant:
        return tenant
    auth_user = getattr(request, "auth", None)
    if auth_user and getattr(auth_user, "tenant", None):
        return auth_user.tenant
    raise ValueError("Tenant não autenticado no pedido.")
