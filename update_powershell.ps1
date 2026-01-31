# PowerShell Güncelleme Scripti
# Bu script'i kendi terminalinizde çalıştırın: .\update_powershell.ps1

Write-Host "=== PowerShell Güncelleme İşlemi ===" -ForegroundColor Cyan
Write-Host ""

# 1. Mevcut PowerShell sürümünü kontrol et
Write-Host "1. Mevcut PowerShell sürümü kontrol ediliyor..." -ForegroundColor Yellow
$currentVersion = $PSVersionTable.PSVersion
Write-Host "   Mevcut sürüm: $currentVersion" -ForegroundColor Green
Write-Host ""

# 2. Winget ile mevcut PowerShell kurulumlarını listele
Write-Host "2. Mevcut PowerShell kurulumları listeleniyor..." -ForegroundColor Yellow
winget list Microsoft.PowerShell
Write-Host ""

# 3. Kullanıcıya onay sor
$response = Read-Host "Mevcut PowerShell'i kaldırmak ve yenisini yüklemek istiyor musunuz? (E/H)"
if ($response -ne "E" -and $response -ne "e") {
    Write-Host "İşlem iptal edildi." -ForegroundColor Red
    exit
}

# 4. Eski PowerShell'i kaldır
Write-Host "3. Eski PowerShell kaldırılıyor..." -ForegroundColor Yellow
try {
    winget uninstall --id Microsoft.Powershell --accept-package-agreements --accept-source-agreements
    Write-Host "   Eski PowerShell kaldırıldı." -ForegroundColor Green
} catch {
    Write-Host "   Uyarı: Kaldırma işlemi tamamlanamadı veya PowerShell zaten kaldırılmış." -ForegroundColor Yellow
}
Write-Host ""

# 5. Yeni PowerShell'i yükle
Write-Host "4. Yeni PowerShell yükleniyor..." -ForegroundColor Yellow
winget install --id Microsoft.Powershell --source winget --accept-package-agreements --accept-source-agreements

Write-Host ""
Write-Host "=== İşlem Tamamlandı ===" -ForegroundColor Cyan
Write-Host "Yeni PowerShell'i kullanmak için terminali yeniden başlatın veya yeni bir terminal açın." -ForegroundColor Green

