"""
apps/tenants/middleware.py — Injecção automática de tenant em cada request.
"""
from django.http import JsonResponse
from ninja_jwt.tokens import AccessToken
from apps.tenants.models import Tenant


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # Rotas públicas que não precisam de tenant
        self.public_paths = [
            "/api/v1/auth/login",
            "/api/v1/auth/register",
            "/api/v1/auth/refresh",
            "/api/v1/auth/token",
            "/api/v1/tenants/register",
            "/api/v1/healthcheck",
            "/api/v1/docs",
            "/api/v1/openapi.json",
            "/admin/",
            "/static/",
            "/media/",
        ]

    def __call__(self, request):
        # Permitir preflight CORS e rotas públicas sem autenticação
        if request.method == "OPTIONS" or any(request.path.startswith(p) for p in self.public_paths):
            return self.get_response(request)

        # Extrair tenant do JWT quando presente
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            try:
                token = AccessToken(auth_header.split(" ")[1])
                tenant_id = token.get("tenant_id")
                if tenant_id:
                    request.tenant = Tenant.objects.get(id=tenant_id, is_active=True)
                else:
                    request.tenant = None
            except Exception:
                return JsonResponse(
                    {"detail": "Token inválido ou expirado. Faça login novamente."},
                    status=401,
                )
        else:
            request.tenant = None

        return self.get_response(request)
