# RØDECaster Duo — SMART Pads setup (Windows)

Guide for assigning sounds, song clips, or audio clips to the Duo pads.

Official references:

- [Using the SMART Pads](https://rode.com/en-us/user-guides/rodecaster-duo/using-the-smart-pads)
- [RØDECaster App](https://rode.com/en-us/apps/rodecaster-app)
- Windows download: https://update.rode.com/rc-app/RODECaster_App_WIN.zip

## What you actually have on the Duo

- **6 physical SMART pads** (colored buttons)
- **2 bank buttons** to switch banks
- **8 banks × 6 pads = 48 actions** total
- Internal storage for sounds: **about 4 GB**
- Pad types: **Sound**, **Effects**, **Mixer**, **Trigger**, **Quick Dial**

If you counted “8 buttons,” that is usually the 6 pads plus the 2 bank switchers. Sounds go on the pads; bank buttons only change which bank is active.

Use the **RØDECaster App** on Windows for the Duo (not the separate RØDE Central app used for wireless mics).

## Before you start

1. Windows 10 (1803+) or newer.
2. Convert clips to **MP3 or WAV only** (other formats will fail).
3. Short clips work best for live pads (intros, stings, SFX, short song bumps).
4. Stop any live stream/recording first — Customize SMART Pads puts the Duo in **Transfer Mode** (audio I/O is unavailable while loading).

## Method A — Load clips from the PC (recommended)

1. Plug the Duo into the PC with USB-C (use a USB-C→USB-A cable if the PC has only USB-A).
2. Download and install the RØDECaster App:  
   https://update.rode.com/rc-app/RODECaster_App_WIN.zip  
   Or open the page: https://rode.com/en-us/apps/rodecaster-app
3. Open the app → click **RØDECaster Duo** on the left.
4. Update firmware if the app prompts you.
5. Click **Customize SMART Pads**.
6. Pick the **bank** you want (Bank 1 is a good first live bank).
7. Click the target pad.
   - If it is not a Sound pad, click **Clear**, then set type to **Sound**.
8. Drag an **MP3/WAV** onto **Drag & Drop** (or use the file chooser if shown).
9. Rename the pad (e.g. `Intro`, `Laugh`, `Outro`) so the Duo screen stays readable.
10. Set playback mode (see below).
11. Repeat for pads 1–6, then switch bank and fill more banks if needed.
12. Exit Customize / disconnect Transfer Mode when done, then tap each pad on the Duo to test.

### Suggested Bank 1 layout (example)

| Pad | Name | Clip idea | Mode |
| --- | --- | --- | --- |
| 1 | Intro | Show open sting | One Shot |
| 2 | Outro | End sting | One Shot |
| 3 | Laugh | Short SFX | One Shot |
| 4 | Applause | Short SFX | One Shot |
| 5 | Bed | Soft music bed | Toggle + Loop |
| 6 | Drop | Transition hit | One Shot |

## Method B — Record straight onto a pad (on the device)

Useful for capturing a mic line, Bluetooth, USB, or any source already routed into the Duo.

1. Make sure the source is audible in the main mix (not muted).
2. Press **+** on the pad you want.
3. Choose **Sound**.
4. Press **Record**, play/speak the content.
5. Press **Stop**, trim if needed, confirm with the green tick.

## Playback modes (Sound pads)

Set these in the app (Customize SMART Pads → pad → edit) or on the Duo (tap pad → **Edit**):

| Setting | Behavior |
| --- | --- |
| **Toggle** | First press starts, second press stops |
| **One Shot** | Plays from the start; re-press restarts; cannot force-stop except letting it end or fading the SMART Pads fader |
| **Hold** | Plays only while you hold the pad |
| **Loop** | Repeats until stopped (not available with One Shot) |
| **Replay / Continue** | With Toggle: restart from the beginning vs resume |

Tips:

- Stings / SFX → **One Shot**
- Music beds → **Toggle + Loop**
- Momentary hits → **Hold**

## On-device menu (without the app)

1. Tap the SMART Pads icon on the main screen, or Settings cog → **SMART Pads**.
2. Tap an empty pad, or tap a pad → **Clear**.
3. Choose type (**Sound**, etc.) and configure.

You still need the RØDECaster App (or on-device record) to get file-based clips onto the unit.

## Windows helper script in this repo

Run on your PC (PowerShell):

```powershell
cd path\to\Clashi
.\scripts\Prepare-RodeCasterPads.ps1
```

What it does:

- Creates `RodeCasterPads\Bank01` … `Bank08` with `Pad1`–`Pad6` folders
- Validates that staged files are `.mp3` / `.wav`
- Opens the RØDECaster App download page
- Prints a pad-by-pad checklist

It cannot push files into the Duo by itself — Rode only allows loading through the RØDECaster App UI / on-device record.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| “Error assigning pad” | Use MP3 or WAV; re-export the clip; free some of the 4 GB storage |
| Duo not listed in app | Try another USB cable/port; restart Duo + app; update firmware |
| No sound when recording to a pad | Unmute source, raise channel, ensure it is in the main mix |
| Can’t stream while loading pads | Expected in Transfer Mode — load pads when offline |

## After pads are loaded

1. In **Audio Setup** (RØDECaster App), keep the **SMART Pads** channel assigned to a fader.
2. Set that fader to a safe level before going live.
3. Color / name pads so you can hit them without looking at the PC.
