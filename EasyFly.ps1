# Easy Fly Airport Management System - PowerShell Launcher
# Single click: Run in Chrome
# Right click -> Open with: Choose VS Code

param(
    [string]$Action = "run"
)

# Set window title
$Host.UI.RawUI.WindowTitle = "Easy Fly Airport Management System"

function Show-Banner {
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "  ✈️  EASY FLY AIRPORT MANAGEMENT SYSTEM  ✈️" -ForegroundColor Yellow
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "🚀 Enhanced Airport Management with Advanced Features:" -ForegroundColor Green
    Write-Host "   🗺️  Interactive Airport Map with Smart Navigation" -ForegroundColor White
    Write-Host "   🏷️  Floating Offers Widget on All Pages" -ForegroundColor White
    Write-Host "   🧭 Turn-by-turn Directions System" -ForegroundColor White
    Write-Host "   ✈️  Real-time Flight Status" -ForegroundColor White
    Write-Host "   🤖 AI Assistant" -ForegroundColor White
    Write-Host "   🚨 Emergency Services" -ForegroundColor White
    Write-Host ""
}

function Start-InChrome {
    Write-Host "🌐 Starting Easy Fly in Google Chrome..." -ForegroundColor Green
    
    # Chrome paths to check
    $ChromePaths = @(
        "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "${env:LOCALAPPDATA}\Google\Chrome\Application\chrome.exe"
    )
    
    $ChromeFound = $false
    foreach ($Path in $ChromePaths) {
        if (Test-Path $Path) {
            $LoginPath = Join-Path $PSScriptRoot "login.html"
            Start-Process $Path -ArgumentList $LoginPath
            $ChromeFound = $true
            break
        }
    }
    
    if (-not $ChromeFound) {
        Write-Host "⚠️ Chrome not found. Opening in default browser..." -ForegroundColor Yellow
        Start-Process (Join-Path $PSScriptRoot "login.html")
    }
    
    Write-Host ""
    Write-Host "✅ Application started successfully!" -ForegroundColor Green
    Write-Host ""
}

function Show-Instructions {
    Write-Host "📋 LOGIN CREDENTIALS:" -ForegroundColor Cyan
    Write-Host "   • admin / admin123" -ForegroundColor White
    Write-Host "   • testuser / password123" -ForegroundColor White  
    Write-Host "   • johndoe / john123" -ForegroundColor White
    Write-Host "   • janesmith / jane123" -ForegroundColor White
    Write-Host ""
    
    Write-Host "🎯 KEY FEATURES TO TEST:" -ForegroundColor Cyan
    Write-Host "   1. 🏷️ Floating Offers Widget (bottom-right on all pages except login/offers)" -ForegroundColor White
    Write-Host "   2. 🗺️ Interactive Map with search and navigation" -ForegroundColor White
    Write-Host "   3. 🧭 Turn-by-turn directions with visual routes" -ForegroundColor White
    Write-Host "   4. ✈️ Real-time flight status updates" -ForegroundColor White
    Write-Host "   5. 🤖 AI Assistant for airport help" -ForegroundColor White
    Write-Host "   6. 🚨 Emergency services and contacts" -ForegroundColor White
    Write-Host ""
    
    Write-Host "🚫 NO FOOTER TEXT:" -ForegroundColor Green
    Write-Host "   ✅ All pages now have clean endings with no footer text" -ForegroundColor White
    Write-Host "   ✅ No 'Easy Fly Airport Management' or copyright text at bottom" -ForegroundColor White
    Write-Host ""
}

function Open-InVSCode {
    Write-Host "👨‍💻 Opening project in Visual Studio Code..." -ForegroundColor Magenta
    
    # Try to find VS Code
    $VSCodePaths = @(
        "${env:LOCALAPPDATA}\Programs\Microsoft VS Code\Code.exe",
        "${env:ProgramFiles}\Microsoft VS Code\Code.exe",
        "${env:ProgramFiles(x86)}\Microsoft VS Code\Code.exe"
    )
    
    $VSCodeFound = $false
    foreach ($Path in $VSCodePaths) {
        if (Test-Path $Path) {
            Start-Process $Path -ArgumentList $PSScriptRoot
            $VSCodeFound = $true
            break
        }
    }
    
    if (-not $VSCodeFound) {
        Write-Host "⚠️ VS Code not found. Opening folder in File Explorer..." -ForegroundColor Yellow
        Start-Process explorer.exe -ArgumentList $PSScriptRoot
    }
}

function Show-ProjectInfo {
    Write-Host "📁 PROJECT INFORMATION:" -ForegroundColor Cyan
    Write-Host "   📂 Location: $PSScriptRoot" -ForegroundColor White
    Write-Host "   📄 Main Files: login.html, dashboard.html, interactive_map.html, offers.html" -ForegroundColor White
    Write-Host "   🔧 Backend: app.py (Flask server)" -ForegroundColor White
    Write-Host "   📱 Widget: offers_widget.js (floating offers)" -ForegroundColor White
    Write-Host ""
    
    Write-Host "🎮 USAGE:" -ForegroundColor Cyan
    Write-Host "   • Single Click this file: Run in Chrome" -ForegroundColor White
    Write-Host "   • Right Click > Open with > VS Code: Edit code" -ForegroundColor White
    Write-Host "   • Run 'run_project.bat': Alternative launcher" -ForegroundColor White
    Write-Host ""
}

# Main execution
Clear-Host
Show-Banner

switch ($Action.ToLower()) {
    "run" {
        Start-InChrome
        Show-Instructions
        Show-ProjectInfo
        
        Write-Host "============================================================" -ForegroundColor Cyan
        Write-Host "🛫 Easy Fly is ready for takeoff! Enjoy your journey! ✈️" -ForegroundColor Yellow
        Write-Host "============================================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Press any key to close..." -ForegroundColor Gray
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }
    "edit" {
        Show-Banner
        Open-InVSCode
        Show-ProjectInfo
    }
    default {
        Start-InChrome
        Show-Instructions
        Show-ProjectInfo
    }
}
