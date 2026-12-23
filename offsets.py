"""
All offsets are placeholders. Re-derive per game update with
Il2CppDumper + IDA/Ghidra or GameGuardian, then update this file
and push — the Actions workflow rebuilds the APK.

Offsets are relative to the process base of the loaded module.
"""

# module that holds the game logic
MODULE_NAME = "libil2cpp.so"

# process names to hunt for (Free Fire normal / MAX)
TARGET_PROCESSES = [
    "com.dts.freefireth",
    "com.dts.freefiremax",
]

# --- base pointer chain ------------------------------------------------
# base + GAME_CONTEXT -> [ptr] -> [ptr] -> world struct
GAME_CONTEXT   = 0x0
LOCAL_PLAYER   = 0x0   # + offset from world
ENTITY_LIST    = 0x0   # + offset from world (head of linked list)
ENTITY_COUNT   = 0x0   # + offset from world (int)
VIEW_MATRIX    = 0x0   # + offset from world (float[16])

# --- per-entity fields -------------------------------------------------
ENT_POS        = 0x0   # vec3
ENT_HEAD_POS   = 0x0   # vec3
ENT_TEAM       = 0x0   # int
ENT_HEALTH     = 0x0   # float (0-100)
ENT_IS_DEAD    = 0x0   # byte
ENT_IS_LOCAL   = 0x0   # byte
ENT_NAME       = 0x0   # char[32]
ENT_NEXT       = 0x0   # ptr to next entity (linked list)

ENTITY_STRIDE  = 0x0   # use only if list is a flat array
MAX_ENTITIES   = 128
