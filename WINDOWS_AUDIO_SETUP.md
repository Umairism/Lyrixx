# Windows Audio Settings Fix for Lyrixx

## Step-by-Step Guide to Enable Stereo Mix

### Step 1: Access Sound Settings
1. **Right-click** the speaker icon in your system tray (bottom-right corner)
2. Select **"Open Sound settings"**

### Step 2: Open Sound Control Panel  
1. In the Sound settings window, scroll down
2. Click **"Sound Control Panel"** (under Related settings)
3. This opens the classic Windows Sound dialog

### Step 3: Enable Stereo Mix
1. Click the **"Recording"** tab
2. Look for **"Stereo Mix"** in the list
3. If you don't see it:
   - Right-click in empty space
   - Check **"Show Disabled Devices"**
   - Check **"Show Disconnected Devices"**
4. **Right-click** on **"Stereo Mix"**
5. Select **"Enable"**

### Step 4: Set Stereo Mix as Default
1. **Right-click** on **"Stereo Mix"** 
2. Select **"Set as Default Device"**
3. You should see a green checkmark on Stereo Mix

### Step 5: Adjust Stereo Mix Volume
1. **Right-click** on **"Stereo Mix"**
2. Select **"Properties"**
3. Go to the **"Levels"** tab
4. Set the volume slider to **70-80%**
5. Make sure it's not muted (no red X)
6. Click **"OK"**

### Step 6: Test Audio Playback
1. **Play music** from Spotify, YouTube, or any source
2. **Turn up your speakers/headphones** so you can hear the music
3. In the Recording tab, you should see **green bars moving** next to Stereo Mix

## Quick Test Command
After making these changes, run this in your Lyrixx folder:
```
python test_audio.py
```

You should see:
- RMS level > 0.01 (not 0.000000)
- Frequency analysis showing music content

## Alternative: Use Microphone Temporarily
If Stereo Mix doesn't work, you can temporarily test with microphone:
1. Play music on speakers (not headphones)
2. Use built-in microphone to capture the audio
3. This isn't ideal but proves the recognition works

## Troubleshooting
- **No Stereo Mix device**: Some audio drivers don't support it
- **Stereo Mix shows 0 volume**: Driver issue, try updating Realtek drivers  
- **Still no audio**: Consider VB-Audio Virtual Cable as alternative
