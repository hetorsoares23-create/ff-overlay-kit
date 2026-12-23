# ff-overlay-kit

Root-based control panel for Free Fire on Android. Reads process memory
via a root shell (`su`), exposes ESP/aimbot/xray/fly toggles, and
compiles to an APK through GitHub Actions.

## Requirements

- Android device with active root (KazeSU / Magisk / KernelSU)
- Target game on the DenyList, SUSFS/stealth enabled
- GitHub repo with Actions enabled

## Build

Push to `main` → Actions tab → `Build APK` → download `ff-overlay-kit-apk`.

Or locally:

    pip install buildozer cython==0.29.36
    buildozer android debug
    adb install -r bin/ffoverlaykit-0.1.0-arm64-v8a-debug.apk

## Offsets

All values in `offsets.py` are placeholders. Re-derive per game update
with Il2CppDumper + IDA/Ghidra or GameGuardian, update the file, push.
The workflow rebuilds automatically.

## Usage

1. Apply root (KazeSU / DirtyFrag) before launching the game.
2. Add the game to DenyList and enable stealth/SUSFS.
3. Open the panel → **Acquire Root** → **Attach to Game**.
4. Flip toggles.

## Notes

- Root is temporary — reboot kills it, reapply before each session.
- Server-side behavior detection is real. Test on a throwaway account.
- Cross-process `/proc/<pid>/mem` reads may be blocked by SELinux on
  some builds; if reads return zeros, the root shell needs
  CAP_SYS_PTRACE or SELinux permissive for that context.
