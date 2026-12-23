"""
Root-based memory reader. Spawns a persistent `su` shell and issues
reads/writes against /proc/<pid>/mem. Requires active root (KazeSU /
Magisk / KernelSU) with the target game on the DenyList.

SELinux note: some Android builds block cross-process /proc reads even
for root unless ptrace attach succeeds. If reads return zeros, the
root context needs CAP_SYS_PTRACE or SELinux permissive for the shell.
"""

import subprocess
import struct
from typing import Optional

from offsets import (
    MODULE_NAME, TARGET_PROCESSES,
    GAME_CONTEXT, LOCAL_PLAYER, ENTITY_LIST,
    VIEW_MATRIX,
)


class RootShell:
    """Persistent `su` shell. One process, many commands."""

    def __init__(self):
        self.proc = None

    def open(self) -> bool:
        try:
            self.proc = subprocess.Popen(
                ["su"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            return self.run("id") is not None
        except Exception:
            self.proc = None
            return False

    def close(self):
        if self.proc:
            try:
                self.proc.stdin.write("exit\n")
                self.proc.stdin.flush()
            except Exception:
                pass
            self.proc = None

    def run(self, cmd: str) -> str:
        if not self.proc:
            return ""
        marker = "__NYK_END__"
        self.proc.stdin.write(f"{cmd}; echo {marker}\n")
        self.proc.stdin.flush()
        out = []
        while True:
            line = self.proc.stdout.readline()
            if not line or marker in line:
                break
            out.append(line.rstrip("\n"))
        return "\n".join(out)


class Memory:
    def __init__(self, shell: RootShell):
        self.sh = shell
        self.pid: Optional[int] = None
        self.base: int = 0

    # ---- discovery ----------------------------------------------------

    def attach(self) -> bool:
        for pkg in TARGET_PROCESSES:
            pid = self.sh.run(f"pidof {pkg}").strip()
            if pid.isdigit():
                self.pid = int(pid)
                break
        if not self.pid:
            return False

        maps = self.sh.run(f"cat /proc/{self.pid}/maps")
        for line in maps.splitlines():
            if MODULE_NAME in line:
                parts = line.split()
                if parts and "-" in parts[0]:
                    self.base = int(parts[0].split("-")[0], 16)
                    return True
        return False

    # ---- raw IO -------------------------------------------------------

    def read(self, addr: int, size: int) -> bytes:
        if not self.pid:
            return b""
        cmd = (
            f"dd if=/proc/{self.pid}/mem bs=1 skip={addr} count={size} "
            f"2>/dev/null | xxd -p -c 256"
        )
        hexstr = self.sh.run(cmd).strip().replace("\n", "")
        try:
            return bytes.fromhex(hexstr)
        except ValueError:
            return b""

    def write(self, addr: int, data: bytes) -> bool:
        if not self.pid:
            return False
        hexstr = data.hex()
        tmp = "/data/local/tmp/.nk_patch"
        cmd = (
            f"echo {hexstr} | xxd -r -p > {tmp} && "
            f"dd if={tmp} of=/proc/{self.pid}/mem bs=1 seek={addr} "
            f"count={len(data)} conv=notrunc 2>/dev/null && rm -f {tmp}"
        )
        self.sh.run(cmd)
        return True

    # ---- typed helpers ------------------------------------------------

    def u32(self, addr: int) -> int:
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if len(b) == 4 else 0

    def i32(self, addr: int) -> int:
        b = self.read(addr, 4)
        return struct.unpack("<i", b)[0] if len(b) == 4 else 0

    def f32(self, addr: int) -> float:
        b = self.read(addr, 4)
        return struct.unpack("<f", b)[0] if len(b) == 4 else 0.0

    def vec3(self, addr: int) -> tuple:
        b = self.read(addr, 12)
        return struct.unpack("<3f", b) if len(b) == 12 else (0.0, 0.0, 0.0)

    # ---- game access --------------------------------------------------

    def world(self) -> int:
        if not self.base:
            return 0
        return self.u32(self.base + GAME_CONTEXT)

    def local_player(self) -> int:
        w = self.world()
        return self.u32(w + LOCAL_PLAYER) if w else 0

    def entities(self) -> list:
        w = self.world()
        if not w:
            return []
        head = self.u32(w + ENTITY_LIST)
        out = []
        seen = 0
        while head and seen < 128:
            out.append(head)
            nxt = self.u32(head + 0x0)  # ENT_NEXT — update when offsets land
            if not nxt or nxt == head:
                break
            head = nxt
            seen += 1
        return out

    def view_matrix(self) -> list:
        w = self.world()
        if not w:
            return [0.0] * 16
        b = self.read(w + VIEW_MATRIX, 64)
        return list(struct.unpack("<16f", b)) if len(b) == 64 else [0.0] * 16


def world_to_screen(pos, matrix, width, height):
    """Return (x, y) or None if behind camera."""
    x, y, z = pos
    m = matrix
    cx = m[0] * x + m[4] * y + m[8]  * z + m[12]
    cy = m[1] * x + m[5] * y + m[9]  * z + m[13]
    cw = m[3] * x + m[7] * y + m[11] * z + m[15]
    if cw < 0.01:
        return None
    sx = (width  * 0.5) + (cx / cw) * width  * 0.5
    sy = (height * 0.5) - (cy / cw) * height * 0.5
    return (sx, sy)
