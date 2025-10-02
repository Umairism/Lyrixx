# Windows Audio Settings Fix for Stereo Mix
# Run this PowerShell script as Administrator

Write-Host "🎵 Lyrixx - Windows Audio Settings Fix 🎵" -ForegroundColor Cyan
Write-Host ""

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")

if (-not $isAdmin) {
    Write-Host "⚠️  This script should be run as Administrator for best results" -ForegroundColor Yellow
    Write-Host "   Right-click PowerShell and 'Run as Administrator'" -ForegroundColor Yellow
    Write-Host ""
}

Write-Host "Step 1: Opening Windows Sound Settings..." -ForegroundColor Green
# Open Windows Sound settings
Start-Process "ms-settings:sound"
Start-Sleep 2

Write-Host "Step 2: Opening Sound Control Panel..." -ForegroundColor Green
# Open classic Sound Control Panel
Start-Process "mmsys.cpl"
Start-Sleep 3

Write-Host ""
Write-Host "🔧 Manual Steps Required:" -ForegroundColor Yellow
Write-Host "1. In the Sound Control Panel window that just opened:" -ForegroundColor White
Write-Host "   → Click the 'Recording' tab" -ForegroundColor Cyan
Write-Host "   → Look for 'Stereo Mix'" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. If you DON'T see Stereo Mix:" -ForegroundColor White
Write-Host "   → Right-click in empty space" -ForegroundColor Cyan
Write-Host "   → Check 'Show Disabled Devices'" -ForegroundColor Cyan
Write-Host "   → Check 'Show Disconnected Devices'" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Enable Stereo Mix:" -ForegroundColor White
Write-Host "   → Right-click on 'Stereo Mix'" -ForegroundColor Cyan
Write-Host "   → Select 'Enable'" -ForegroundColor Cyan
Write-Host "   → Right-click again and 'Set as Default Device'" -ForegroundColor Cyan
Write-Host ""
Write-Host "4. Adjust Volume:" -ForegroundColor White
Write-Host "   → Right-click 'Stereo Mix' → 'Properties'" -ForegroundColor Cyan
Write-Host "   → Go to 'Levels' tab" -ForegroundColor Cyan
Write-Host "   → Set volume to 70-80%" -ForegroundColor Cyan
Write-Host "   → Make sure it's not muted" -ForegroundColor Cyan
Write-Host "   → Click 'OK'" -ForegroundColor Cyan
Write-Host ""
Write-Host "5. Test:" -ForegroundColor White
Write-Host "   → Play music" -ForegroundColor Cyan
Write-Host "   → In Recording tab, you should see green bars next to Stereo Mix" -ForegroundColor Cyan
Write-Host ""

Write-Host "Press any key when you've completed these steps..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host ""
Write-Host "Testing audio capture..." -ForegroundColor Green

# Test audio capture
try {
    $testScript = @"
import sounddevice as sd
import numpy as np

# Find Stereo Mix
devices = sd.query_devices()
stereo_mix_id = None
for i, device in enumerate(devices):
    if 'stereo mix' in device['name'].lower():
        stereo_mix_id = i
        break

if stereo_mix_id is not None:
    print(f"Testing Stereo Mix: {sd.query_devices(stereo_mix_id)['name']}")
    # Record 2 seconds
    recording = sd.rec(int(2 * 44100), samplerate=44100, channels=1, device=stereo_mix_id)
    sd.wait()
    
    audio_data = recording.flatten()
    rms = np.sqrt(np.mean(audio_data**2))
    
    if rms > 0.01:
        print(f"✅ SUCCESS! RMS: {rms:.4f} - Stereo Mix is working!")
    elif rms > 0.001:
        print(f"⚠️  WEAK SIGNAL: RMS: {rms:.4f} - Volume might be too low")
    else:
        print(f"❌ NO SIGNAL: RMS: {rms:.4f} - Stereo Mix not capturing audio")
else:
    print("❌ Stereo Mix device not found")
"@

    $testScript | Out-File -FilePath "temp_audio_test.py" -Encoding UTF8
    python "temp_audio_test.py"
    Remove-Item "temp_audio_test.py" -ErrorAction SilentlyContinue
    
} catch {
    Write-Host "Error running audio test: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "If Stereo Mix is working, you can now run your Lyrixx app!" -ForegroundColor Green
Write-Host "If not, you may need to:" -ForegroundColor Yellow
Write-Host "- Update your Realtek audio drivers" -ForegroundColor Yellow
Write-Host "- Use VB-Audio Virtual Cable as alternative" -ForegroundColor Yellow
