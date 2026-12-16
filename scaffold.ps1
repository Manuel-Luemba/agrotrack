# backend dirs
New-Item -ItemType Directory -Force -Path backend/config/settings | Out-Null
New-Item -ItemType Directory -Force -Path backend/shared | Out-Null
New-Item -ItemType Directory -Force -Path backend/requirements | Out-Null
New-Item -ItemType Directory -Force -Path backend/apps | Out-Null

# apps
$apps = @("tenants","authentication","animals","health","reproduction","weighing","inventory","sales","purchases","finances","crops","employees","reports")
foreach ($a in $apps) {
    New-Item -ItemType Directory -Force -Path "backend/apps/$a" | Out-Null
    Set-Content "backend/apps/$a/__init__.py" ""
    Set-Content "backend/apps/$a/models.py" "# models"
    Set-Content "backend/apps/$a/api.py" "# api"
    Set-Content "backend/apps/$a/schemas.py" "# schemas"
    Set-Content "backend/apps/$a/services.py" "# services"
    Set-Content "backend/apps/$a/tests.py" "# tests"
}

# frontend
$mods = @("animals","health","reproduction","weighing","sales","purchases","inventory","dashboard")
foreach ($m in $mods) {
    New-Item -ItemType Directory -Force -Path "frontend/modules/$m/components" | Out-Null
    New-Item -ItemType Directory -Force -Path "frontend/modules/$m/composables" | Out-Null
    New-Item -ItemType Directory -Force -Path "frontend/modules/$m/pages" | Out-Null
    New-Item -ItemType Directory -Force -Path "frontend/modules/$m/stores" | Out-Null
}

New-Item -ItemType Directory -Force -Path frontend/layouts | Out-Null
New-Item -ItemType Directory -Force -Path frontend/shared/composables | Out-Null
New-Item -ItemType Directory -Force -Path frontend/shared/stores | Out-Null
New-Item -ItemType Directory -Force -Path frontend/shared/types | Out-Null
New-Item -ItemType Directory -Force -Path frontend/shared/components/ui | Out-Null
New-Item -ItemType Directory -Force -Path frontend/public | Out-Null

Set-Content backend/config/__init__.py ""
Set-Content backend/config/settings/__init__.py ""
Set-Content backend/shared/__init__.py ""
Write-Host "Estrutura criada com sucesso!"
