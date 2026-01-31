@echo off
chcp 65001 >nul
echo === PowerShell Güncelleme İşlemi ===
echo.
echo Bu script sizi adım adım yönlendirecektir.
echo.
echo 1. Mevcut PowerShell sürümü kontrol ediliyor...
powershell -Command "$PSVersionTable.PSVersion"
echo.
echo 2. Mevcut PowerShell kurulumları listeleniyor...
winget list Microsoft.PowerShell
echo.
echo 3. Eski PowerShell kaldırılıyor (onay istenecek)...
winget uninstall --id Microsoft.Powershell
echo.
echo 4. Yeni PowerShell yükleniyor...
winget install --id Microsoft.Powershell --source winget
echo.
echo === İşlem Tamamlandı ===
echo Yeni PowerShell'i kullanmak için terminali yeniden başlatın.
pause

