# ============================================================
#  PROYECTO PESCA WOW  -  Desarrollado por CUERVO 49 ;)
#  Preparacion automatica: deja cualquier PC Windows listo.
#  Valida Python, crea el entorno, instala librerias y ejecuta.
# ============================================================
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $dir
Write-Host "== PROYECTO PESCA WOW - preparacion automatica ==" -ForegroundColor Cyan

function Find-Python {
    # Devuelve el comando de Python 3 que encuentre, o $null.
    foreach ($c in @("py -3.12", "py -3", "python", "python3")) {
        $exe, $arg = $c.Split(" ", 2)
        try {
            $v = & $exe $arg --version 2>$null
            if ($LASTEXITCODE -eq 0 -and $v -match "Python 3") { return $c }
        } catch {}
    }
    return $null
}

$py = Find-Python
if (-not $py) {
    Write-Host "No encontre Python. Intentando instalarlo con winget..." -ForegroundColor Yellow
    try {
        winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    } catch {
        Write-Host "No pude instalar Python automaticamente." -ForegroundColor Red
    }
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    $py = Find-Python
}
if (-not $py) {
    Write-Host "Instala Python 3.12 desde https://www.python.org/downloads/ (marca 'Add to PATH') y vuelve a abrir." -ForegroundColor Red
    Read-Host "Enter para salir"
    exit 1
}
Write-Host "Python: $py" -ForegroundColor Green

# Entorno propio
if (-not (Test-Path "$dir\.venv\Scripts\python.exe")) {
    Write-Host "Creando entorno (.venv)..." -ForegroundColor Yellow
    $exe, $arg = $py.Split(" ", 2)
    if ($arg) { & $exe $arg -m venv "$dir\.venv" } else { & $exe -m venv "$dir\.venv" }
}
$vpy = "$dir\.venv\Scripts\python.exe"

# Librerias (solo la primera vez: marca .deps_ok)
if (-not (Test-Path "$dir\.venv\.deps_ok")) {
    Write-Host "Instalando librerias (una sola vez)..." -ForegroundColor Yellow
    & $vpy -m pip install --upgrade pip
    & $vpy -m pip install -r "$dir\requirements.txt"
    if ($LASTEXITCODE -eq 0) { New-Item -ItemType File -Force "$dir\.venv\.deps_ok" | Out-Null }
}

Write-Host "Todo listo. Ejecutando el detector..." -ForegroundColor Green
& $vpy "$dir\detector_pesca.py"
