# Instalador de la Plataforma de Proyectos de Investigacion (UNJBG) para Windows.
# Uso: doble clic en instalar.bat. Instala WSL 2 y Docker Desktop si faltan (puede pedir reiniciar
# Windows; despues de reiniciar continua solo) y luego instala la plataforma.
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

# --- Permisos de administrador (necesarios para instalar Docker, WSL y abrir el firewall) ---
$esAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $esAdmin) {
    Write-Host 'Se necesitan permisos de administrador. Acepte la ventana de Windows que aparecera.'
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}

$DockerDir = Join-Path $env:ProgramFiles 'Docker\Docker'
$DockerExe = Join-Path $DockerDir 'Docker Desktop.exe'
$DockerUrl = 'https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe'

function Docker-Responde {
    & docker info *> $null
    return ($LASTEXITCODE -eq 0)
}

function Reiniciar-Y-Continuar($motivo) {
    # Al volver a iniciar sesion, el instalador continua solo.
    $bat = Join-Path $PSScriptRoot 'instalar.bat'
    New-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name 'PlataformaProyectosUNJBG' -Value "`"$bat`"" -PropertyType String -Force | Out-Null
    Write-Host ''
    Write-Host "$motivo Es necesario reiniciar Windows." -ForegroundColor Yellow
    Write-Host 'Despues de reiniciar e iniciar sesion, el instalador continuara automaticamente.'
    $r = Read-Host 'Reiniciar ahora? s/n'
    if ($r -match '^[sS]') { Restart-Computer -Force }
    Write-Host 'Reinicie cuando pueda; el instalador continuara al iniciar sesion.'
    Read-Host 'Presione Enter para salir'
    exit
}

Titulo 'Comprobando requisitos de Windows'
$build = [Environment]::OSVersion.Version.Build
if ($build -lt 19045) {
    Fallar "Este Windows (compilacion $build) es antiguo para Docker Desktop. Se necesita Windows 10 22H2 (19045) o Windows 11. Actualice Windows y vuelva a intentarlo."
}
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$hipervisor = (Get-CimInstance Win32_ComputerSystem).HypervisorPresent
if (-not $cpu.VirtualizationFirmwareEnabled -and -not $hipervisor) {
    Fallar 'La virtualizacion esta desactivada. Entre a la BIOS/UEFI de la laptop, active "Intel VT-x" o "AMD-V/SVM", guarde y vuelva a ejecutar este instalador.'
}
$ramGB = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
if ($ramGB -lt 8) { Write-Host "Aviso: la laptop tiene $ramGB GB de RAM; se recomiendan 8 GB o mas." -ForegroundColor Yellow }
Write-Host "Windows compilacion $build, $ramGB GB de RAM, virtualizacion disponible."

Titulo 'WSL 2 (subsistema de Linux que usa Docker)'
& wsl.exe --status *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Instalando WSL 2...'
    & wsl.exe --install --no-distribution
    if ($LASTEXITCODE -ne 0) { Fallar 'No se pudo instalar WSL 2. Ejecute en una terminal de administrador: wsl --install --no-distribution' }
    Reiniciar-Y-Continuar 'WSL 2 se instalo.'
}
& wsl.exe --update *> $null
Write-Host 'WSL 2 esta instalado.'

Titulo 'Docker Desktop'
if (-not (Test-Path $DockerExe)) {
    $instalado = $false
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        Write-Host 'Instalando Docker Desktop con winget (descarga de ~600 MB)...'
        & winget install -e --id Docker.DockerDesktop --accept-source-agreements --accept-package-agreements --silent
        $instalado = Test-Path $DockerExe
    }
    if (-not $instalado) {
        $instalador = Join-Path $env:TEMP 'DockerDesktopInstaller.exe'
        Write-Host 'Descargando Docker Desktop (~600 MB, puede tardar)...'
        & curl.exe -L --fail -o $instalador $DockerUrl
        if ($LASTEXITCODE -ne 0) { Fallar 'No se pudo descargar Docker Desktop. Revise la conexion a internet.' }
        Write-Host 'Instalando Docker Desktop (unos minutos)...'
        $p = Start-Process -FilePath $instalador -ArgumentList 'install', '--quiet', '--accept-license', '--backend=wsl-2' -Wait -PassThru
        Remove-Item $instalador -ErrorAction SilentlyContinue
        if (-not (Test-Path $DockerExe)) { Fallar "La instalacion de Docker Desktop no termino (codigo $($p.ExitCode))." }
    }
    & net.exe localgroup docker-users $env:USERNAME /add *> $null
    Reiniciar-Y-Continuar 'Docker Desktop se instalo.'
}

$env:Path = "$(Join-Path $DockerDir 'resources\bin');$env:Path"
if (-not (Docker-Responde)) {
    Write-Host 'Iniciando Docker Desktop...'
    # explorer.exe lo abre con el usuario normal, no como administrador
    Start-Process explorer.exe "`"$DockerExe`""
    $listo = $false
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Seconds 5
        if (Docker-Responde) { $listo = $true; break }
        if ($i % 6 -eq 5) { Write-Host '  ...esperando a Docker Desktop (si muestra una ventana de bienvenida o licencia, aceptela)' }
    }
    if (-not $listo) { Fallar 'Docker Desktop no termino de iniciar. Abralo, espere a que diga "Engine running" y vuelva a ejecutar este instalador.' }
}
Write-Host 'Docker Desktop esta funcionando.'

# Que Docker Desktop arranque al iniciar sesion, para que la plataforma vuelva sola tras un reinicio
$ajustes = Join-Path $env:APPDATA 'Docker\settings-store.json'
if (-not (Test-Path $ajustes)) { $ajustes = Join-Path $env:APPDATA 'Docker\settings.json' }
if (Test-Path $ajustes) {
    try {
        $json = Get-Content $ajustes -Raw | ConvertFrom-Json
        if ($json.PSObject.Properties.Name -contains 'AutoStart') { $json.AutoStart = $true } else { $json | Add-Member AutoStart $true }
        [System.IO.File]::WriteAllText($ajustes, ($json | ConvertTo-Json -Depth 20), (New-Object System.Text.UTF8Encoding $false))
        Write-Host 'Docker Desktop iniciara automaticamente al iniciar sesion.'
    } catch { Write-Host 'Active manualmente en Docker Desktop > Settings > General: "Start Docker Desktop when you sign in".' -ForegroundColor Yellow }
}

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
    Write-Host "Firewall: no se pudo abrir el puerto $puerto. Abralo manualmente en Firewall de Windows." -ForegroundColor Yellow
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
