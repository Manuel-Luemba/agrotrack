import os

apps = [
    'authentication', 'tenants', 'health', 'reproduction', 
    'weighing', 'inventory', 'sales', 'purchases', 'finances'
]

for app in apps:
    path = f"backend/apps/{app}/api.py"
    with open(path, "w") as f:
        f.write("from ninja import Router\n\nrouter = Router()\n")

print("Routers criados com sucesso.")
