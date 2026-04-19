"""
El Rocho — Neon Abyss  TCP game server
---------------------------------------
Each connecting client gets its own subprocess + PTY so Rich colours,
panels, and input prompts work correctly.

Usage:
    python server.py [--host 0.0.0.0] [--port 9999] [--max-clients 10]

Connect:
    telnet localhost 9999
    nc    localhost 9999
"""

import argparse
import fcntl
import os
import select
import socket
import struct
import subprocess
import sys
import termios
import threading
import time

# ── telnet protocol constants ────────────────────────────────────────────────
_IAC  = 255
_WILL = 251
_WONT = 252
_DO   = 253
_DONT = 254
_SB   = 250
_SE   = 240
_ECHO = 1
_SGA  = 3   # suppress go-ahead
_NAWS = 31  # negotiate about window size

_TELNET_INIT = bytes([
    _IAC, _WILL, _SGA,   # we suppress go-ahead
    _IAC, _WILL, _ECHO,  # we handle echo (PTY does it)
    _IAC, _DO,   _NAWS,  # please tell us window size
])


def _strip_telnet(data: bytes, master_fd: int | None = None) -> bytes:
    """
    Remove IAC sequences from raw socket data.
    Optionally applies NAWS window-size reports to the PTY.
    """
    result = bytearray()
    i = 0
    while i < len(data):
        b = data[i]
        if b != _IAC:
            result.append(b)
            i += 1
            continue
        i += 1
        if i >= len(data):
            break
        cmd = data[i]
        i += 1
        if cmd == _SB:
            # collect subnegotiation payload until IAC SE
            payload = bytearray()
            while i < len(data) - 1:
                if data[i] == _IAC and data[i + 1] == _SE:
                    i += 2
                    break
                payload.append(data[i])
                i += 1
            if master_fd and payload and payload[0] == _NAWS and len(payload) >= 5:
                cols = (payload[1] << 8) | payload[2]
                rows = (payload[3] << 8) | payload[4]
                cols = max(40, min(cols, 220)) or 120
                rows = max(20, min(rows, 80))  or 40
                fcntl.ioctl(
                    master_fd, termios.TIOCSWINSZ,
                    struct.pack("HHHH", rows, cols, 0, 0),
                )
        elif cmd in (_WILL, _WONT, _DO, _DONT):
            i += 1   # skip option byte
        # single-byte IAC commands: already consumed
    return bytes(result)


# ── per-client handler ───────────────────────────────────────────────────────

def _handle_client(conn: socket.socket, addr: tuple, game_dir: str, python: str):
    print(f"  [+] {addr[0]}:{addr[1]} connected")
    master_fd = slave_fd = None
    proc = None
    try:
        master_fd, slave_fd = os.openpty()
        fcntl.ioctl(
            master_fd, termios.TIOCSWINSZ,
            struct.pack("HHHH", 40, 120, 0, 0),
        )

        env = {
            **os.environ,
            "TERM":      "xterm-256color",
            "COLORTERM": "truecolor",
            "COLUMNS":   "120",
            "LINES":     "40",
        }
        proc = subprocess.Popen(
            [python, "main.py"],
            stdin=slave_fd, stdout=slave_fd, stderr=slave_fd,
            cwd=game_dir, env=env, close_fds=True,
        )
        os.close(slave_fd)
        slave_fd = None

        conn.sendall(_TELNET_INIT)
        conn.settimeout(None)

        while True:
            if proc.poll() is not None:
                break

            try:
                rlist, _, xlist = select.select([conn, master_fd], [], [conn, master_fd], 0.5)
            except (ValueError, OSError):
                break
            if xlist:
                break

            for fd in rlist:
                if fd is conn:
                    try:
                        data = conn.recv(4096)
                    except OSError:
                        data = b""
                    if not data:
                        return
                    cleaned = _strip_telnet(data, master_fd)
                    if cleaned:
                        try:
                            os.write(master_fd, cleaned)
                        except OSError:
                            return
                elif fd == master_fd:
                    try:
                        data = os.read(master_fd, 4096)
                    except OSError:
                        return
                    if not data:
                        return
                    try:
                        conn.sendall(data)
                    except OSError:
                        return

    except Exception as e:
        print(f"  [!] {addr[0]}:{addr[1]} error: {e}")
    finally:
        if proc and proc.poll() is None:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except Exception:
                proc.kill()
        if slave_fd is not None:
            try:
                os.close(slave_fd)
            except OSError:
                pass
        if master_fd is not None:
            try:
                os.close(master_fd)
            except OSError:
                pass
        try:
            conn.close()
        except OSError:
            pass
        print(f"  [-] {addr[0]}:{addr[1]} disconnected")


# ── server ───────────────────────────────────────────────────────────────────

def run_server(host: str = "0.0.0.0", port: int = 9999, max_clients: int = 10):
    game_dir = os.path.dirname(os.path.abspath(__file__))
    python   = os.path.join(game_dir, ".venv", "bin", "python")

    if not os.path.exists(python):
        print(f"ERROR: venv python not found at {python}", file=sys.stderr)
        sys.exit(1)

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(max_clients)

    sem = threading.Semaphore(max_clients)

    print(f"\n  El Rocho: Neon Abyss — game server")
    print(f"  Listening on {host}:{port}  (max {max_clients} clients)\n")
    print(f"  telnet {host if host != '0.0.0.0' else 'localhost'} {port}")
    print(f"  nc     {host if host != '0.0.0.0' else 'localhost'} {port}\n")

    def _wrapper(conn, addr):
        with sem:
            _handle_client(conn, addr, game_dir, python)

    try:
        while True:
            try:
                conn, addr = srv.accept()
            except KeyboardInterrupt:
                break

            if not sem.acquire(blocking=False):
                try:
                    conn.sendall(b"\r\nServer full. Try again later.\r\n")
                    conn.close()
                except OSError:
                    pass
                continue

            sem.release()   # _wrapper re-acquires inside the thread
            t = threading.Thread(target=_wrapper, args=(conn, addr), daemon=True)
            t.start()
    finally:
        srv.close()
        print("\nServer shut down.")


# ── entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="El Rocho Neon Abyss — TCP game server")
    ap.add_argument("--host",        default="0.0.0.0",  help="Bind address (default 0.0.0.0)")
    ap.add_argument("--port", "-p",  default=9999, type=int, help="TCP port (default 9999)")
    ap.add_argument("--max-clients", default=10,   type=int, help="Max simultaneous players (default 10)")
    args = ap.parse_args()

    run_server(args.host, args.port, args.max_clients)
