from ninja import NinjaAPI
from ninja_jwt.routers.obtain import obtain_pair_router

# ── Importar routers de cada módulo ──────────────────────────
from apps.authentication.api import router as auth_router
from apps.tenants.api import router as tenants_router
from apps.animals.api import router as animals_router
from apps.health.api import router as health_router
from apps.reproduction.api import router as reproduction_router
from apps.weighing.api import router as weighing_router
from apps.inventory.api import router as inventory_router
from apps.sales.api import router as sales_router
from apps.purchases.api import router as purchases_router
from apps.finances.api import router as finances_router

api = NinjaAPI(
    title="AgroTrack API",
    version="1.0.0",
    description="Sistema SaaS de Gestão de Agronegócio",
    urls_namespace="api",
)

# ── Healthcheck (para Render / Railway / Load Balancers) ──────
@api.get("/healthcheck", auth=None, tags=["Sistema"])
def healthcheck(request):
    return {"status": "ok", "service": "agrotrack-api"}

# ── Autenticação (JWT) ────────────────────────────────────────
api.add_router("/auth/token", obtain_pair_router, tags=["Autenticação"])
api.add_router("/auth", auth_router, tags=["Autenticação"])

# ── Tenant (Fazenda) ─────────────────────────────────────────
api.add_router("/tenants", tenants_router, tags=["Fazendas"])

# ── Módulos MVP ───────────────────────────────────────────────
api.add_router("/animals", animals_router, tags=["Animais"])
api.add_router("/health", health_router, tags=["Sanidade"])
api.add_router("/reproduction", reproduction_router, tags=["Reprodução"])
api.add_router("/weighing", weighing_router, tags=["Pesagens"])
api.add_router("/inventory", inventory_router, tags=["Inventário"])
api.add_router("/sales", sales_router, tags=["Vendas"])
api.add_router("/purchases", purchases_router, tags=["Compras"])
api.add_router("/finances", finances_router, tags=["Finanças"])

# ── Módulos Futuros (comentados até à Fase 2) ─────────────────
# from apps.crops.api import router as crops_router
# api.add_router("/crops", crops_router, tags=["Culturas"])
# from apps.employees.api import router as employees_router
# api.add_router("/employees", employees_router, tags=["Funcionários"])
# from apps.reports.api import router as reports_router
# api.add_router("/reports", reports_router, tags=["Relatórios"])
