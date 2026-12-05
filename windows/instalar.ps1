# Instalador de la Plataforma de Proyectos de Investigacion (UNJBG) para Windows.
# Uso: doble clic en instalar.bat (o: powershell -ExecutionPolicy Bypass -File windows\instalar.ps1)
# Se puede ejecutar de nuevo: conserva la configuracion y los datos, y solo actualiza la instalacion.

$ErrorActionPreference = 'Continue'
$Raiz = Split-Path -Parent $PSScriptRoot
Set-Location $Raiz
$EnvFile = Join-Path $Raiz '.env.servidor'
$Compose = @('compose', '-f', 'docker-compose.servidor.yml', '--env-file', '.env.servidor')

function Titulo($texto) { Write-Host ''; Write-Host "== $texto ==" -ForegroundColor Cyan }
function Fallar($texto) { Write-Host ''; Write-Host "ERROR: $texto" -ForegroundColor Red; Read-Host 'Presione Enter para salir'; exit 1 }

function Nueva-Clave([int]$largo = 32) {
    $bytes = New-Object byte[] ($largo * 2)
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $texto = [Convert]::ToBase64String($bytes) -replace '[^A-Za-z0-9]', ''
    return $texto.Substring(0, $largo)
}

function Preguntar($texto, $porDefecto) {
    $respuesta = Read-Host "$texto [$porDefecto]"
    if ([string]::IsNullOrWhiteSpace($respuesta)) { return $porDefecto }
    return $respuesta.Trim()
}

function Leer-Env {
    $valores = @{}
    if (Test-Path $EnvFile) {
        foreach ($linea in Get-Content $EnvFile) {
            if ($linea -match '^\s*([A-Z_]+)=(.*)$') { $valores[$Matches[1]] = $Matches[2].Trim("'") }
        }
    }
    return $valores
}

Titulo 'Comprobando Docker Desktop'
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Fallar 'Docker Desktop no esta instalado. Descarguelo de https://www.docker.com/products/docker-desktop/ e instalelo (con WSL 2), reinicie y vuelva a ejecutar este instalador.'
}
& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Fallar 'Docker Desktop no esta en ejecucion. Abralo, espere a que diga "Engine running" y vuelva a ejecutar este instalador.'
}
Write-Host 'Docker Desktop esta funcionando.'

if (-not (Test-Path $EnvFile)) {
    Titulo 'Configuracion inicial'
    $puerto = Preguntar 'Puerto de la plataforma' '8080'
    $usarNc = Preguntar 'Guardar los documentos en Nextcloud (el NAS)? s/n' 's'
    $lineas = @(
        "PUERTO=$puerto",
        "POSTGRES_PASSWORD=$(Nueva-Clave)",
        "SECRET_KEY=$(Nueva-Clave 48)",
        "ADMIN_PASSWORD=$(Nueva-Clave 12)"
    )
    if ($usarNc -match '^[sS]') {
        Write-Host ''
        Write-Host 'Use una cuenta de Nextcloud exclusiva para la plataforma (por ejemplo "plataforma"), creada por el administrador.'
        Write-Host 'Recomendado: en Nextcloud > Ajustes > Seguridad, cree una "contrasena de aplicacion" y usela aqui.'
        $ncUrl = Preguntar 'Direccion de Nextcloud (red interna)' 'http://IP-DEL-NAS:9999'
        $ncUser = Read-Host 'Usuario de Nextcloud'
        $seguro = Read-Host 'Contrasena de Nextcloud' -AsSecureString
        $ncPass = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($seguro))
        if ($ncPass.Contains("'")) { Fallar "La contrasena de Nextcloud no puede contener comillas simples ('). Cree una contrasena de aplicacion e intente de nuevo." }
        $ncCarpeta = Preguntar 'Carpeta de Nextcloud para la plataforma' 'Plataforma_Proyectos'
        $lineas += @(
            'STORAGE_BACKEND=nextcloud',
            "NEXTCLOUD_URL=$($ncUrl.TrimEnd('/'))",
            "NEXTCLOUD_USER=$ncUser",
            "NEXTCLOUD_PASSWORD='$ncPass'",
            "NEXTCLOUD_ROOT=$ncCarpeta"
        )
    } else {
        $lineas += 'STORAGE_BACKEND=local'
    }
    [System.IO.File]::WriteAllLines($EnvFile, $lineas, (New-Object System.Text.UTF8Encoding $false))
    Write-Host "Configuracion guardada en $EnvFile (no comparta este archivo: contiene las claves)."
} else {
    Write-Host ''
    Write-Host 'Se usara la configuracion existente (.env.servidor). Borre ese archivo para configurar de nuevo.'
}
$cfg = Leer-Env
$puerto = $cfg['PUERTO']

Titulo 'Construyendo e iniciando la plataforma (la primera vez puede tardar 10-20 minutos)'
& docker @Compose up -d --build
if ($LASTEXITCODE -ne 0) { Fallar 'No se pudo iniciar la plataforma. Revise el mensaje anterior (por ejemplo, la conexion a internet).' }

Write-Host 'Esperando a que la plataforma responda...'
$lista = $false
for ($i = 0; $i -lt 60; $i++) {
    try {
        $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 "http://localhost:$puerto/health"
        if ($r.StatusCode -eq 200) { $lista = $true; break }
    } catch { }
    Start-Sleep -Seconds 5
}
if (-not $lista) { Fallar "La plataforma no respondio. Revise: docker compose -f docker-compose.servidor.yml --env-file .env.servidor logs backend" }

Titulo 'Comprobando el almacenamiento de documentos'
& docker @Compose exec -T backend python -m scripts.verificar_almacenamiento
if ($LASTEXITCODE -ne 0) {
    Write-Host 'La plataforma funciona, pero no puede guardar documentos. Revise la direccion, usuario y contrasena de Nextcloud en .env.servidor y ejecute de nuevo este instalador.' -ForegroundColor Yellow
}

Titulo 'Ajustes de Windows'
try {
    if (-not (Get-NetFirewallRule -DisplayName 'Plataforma Proyectos UNJBG' -ErrorAction SilentlyContinue)) {
        New-NetFirewallRule -DisplayName 'Plataforma Proyectos UNJBG' -Direction Inbound -Protocol TCP -LocalPort $puerto -Action Allow -Profile Domain,Private | Out-Null
    }
    Write-Host "Firewall: puerto $puerto abierto para la red local."
} catch {
    Write-Host "Firewall: no se pudo abrir el puerto $puerto (ejecute instalar.bat como administrador para hacerlo automaticamente)." -ForegroundColor Yellow
}
& powercfg /change standby-timeout-ac 0 2>$null
& powercfg /change hibernate-timeout-ac 0 2>$null
Write-Host 'Energia: la laptop no se suspendera mientras este conectada a la corriente.'

$demo = Read-Host 'Cargar datos de demostracion (proyectos y usuarios de ejemplo)? s/N'
if ($demo -match '^[sS]') { & docker @Compose exec -T backend python -m scripts.cargar_demo }

$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
    Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' -and $_.InterfaceAlias -notmatch 'vEthernet|WSL|Loopback' } |
    Select-Object -ExpandProperty IPAddress

Titulo 'Listo'
Write-Host "En esta laptop:          http://localhost:$puerto"
foreach ($ip in $ips) { Write-Host "Desde otras PC de la red: http://${ip}:$puerto" }
Write-Host ''
Write-Host "Usuario: admin   Contrasena: $($cfg['ADMIN_PASSWORD'])" -ForegroundColor Green
Write-Host 'Cambie la contrasena desde Usuarios despues de ingresar.'
Write-Host 'Respaldo de la base de datos: todos los dias a las 2:00 a. m.'
Read-Host 'Presione Enter para terminar'
