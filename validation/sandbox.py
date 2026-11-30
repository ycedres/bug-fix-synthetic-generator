"""Run the verified Nox session inside a bubblewrap sandbox.

Isolation properties of every run:
  * host filesystem mounted read-only; only the disposable workspace and a
    throwaway HOME are writable;
  * the disposable workspace is mounted *at the reference checkout's path* so
    the existing Nox virtualenv (absolute paths) is reused unchanged, while
    the real reference checkout is never written (mount namespace overlay);
  * the reference ``.nox`` directory is mounted read-only;
  * all namespaces unshared (no network), cleared environment, no secrets;
  * ``SKIP_REQUIREMENTS_INSTALL=1`` so Nox never invokes pip;
  * prlimit CPU / address-space / file-size limits and a wall-clock timeout;
  * runs as the invoking unprivileged uid (no fake root).
"""

import os
import shutil
import subprocess
import time

from generator import config
from generator.redact import redact


_PROC_SUPPORT = None


def proc_mount_supported():
    """Whether bwrap may mount a fresh /proc here.

    Containers without CAP_SYS_ADMIN cannot mount procfs; in that case the
    host /proc exposed read-only by ``--ro-bind / /`` is used instead and the
    run record says so.
    """
    global _PROC_SUPPORT
    if _PROC_SUPPORT is None:
        probe = subprocess.run(
            ["bwrap", "--ro-bind", "/", "/", "--unshare-all", "--die-with-parent",
             "--proc", "/proc", "true"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        _PROC_SUPPORT = probe.returncode == 0
    return _PROC_SUPPORT


def bwrap_command(workspace, home, argv):
    ref = str(config.SALT_REF)
    nox_dir = str(config.NOX_DIR)
    args = [
        "bwrap",
        "--ro-bind", "/", "/",
        "--dev", "/dev",
    ]
    if proc_mount_supported():
        args += ["--proc", "/proc"]
    args += [
        "--tmpfs", "/tmp",
        "--bind", str(workspace), ref,
        "--ro-bind", nox_dir, nox_dir,
        "--bind", str(home), str(home),
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--clearenv",
        "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin",
        "--setenv", "HOME", str(home),
        "--setenv", "LANG", "C.UTF-8",
        "--setenv", "SKIP_REQUIREMENTS_INSTALL", "1",
        "--chdir", ref,
        "prlimit",
        f"--cpu={config.SANDBOX_CPU_SECONDS}",
        f"--as={config.SANDBOX_ADDRESS_SPACE}",
        f"--fsize={config.SANDBOX_FILE_SIZE}",
        "--",
        *argv,
    ]
    return args


def nox_argv(node_ids):
    return ["python3", "-m", "nox", "-e", config.NOX_SESSION, "--", *node_ids]


def run_nox(workspace, home, node_ids, log_path):
    """Run focused tests; write the full console log; return a run record."""
    argv = nox_argv(node_ids)
    cmd = bwrap_command(workspace, home, argv)
    started = time.time()
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=config.SANDBOX_WALL_TIMEOUT,
            check=False,
        )
        output = proc.stdout.decode("utf-8", errors="replace")
        exit_code = proc.returncode
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        output = (exc.stdout or b"").decode("utf-8", errors="replace")
        output += f"\n[verifier] TIMEOUT after {config.SANDBOX_WALL_TIMEOUT}s\n"
        exit_code = None
        timed_out = True
    duration = round(time.time() - started, 2)
    # Evidence is committed: never write machine-specific absolute paths.
    output = redact(output)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(output)
    return {
        "argv_in_sandbox": argv,
        "sandbox_command": redact(cmd),
        "proc_mount": "fresh" if proc_mount_supported() else "host-bind",
        "cwd_in_sandbox": redact(str(config.SALT_REF)),
        "nox_exit_code": exit_code,
        "timed_out": timed_out,
        "duration_s": duration,
        "log": os.path.relpath(log_path, config.PROJECT_ROOT),
        "output": output,
    }


def fresh_workspace(name):
    """Copy the pristine snapshot into a new disposable workspace."""
    ws = config.WORK_DIR / f"ws_{name}"
    home = config.WORK_DIR / f"home_{name}"
    for p in (ws, home):
        if p.exists():
            shutil.rmtree(p)
    shutil.copytree(config.BASE_SNAPSHOT, ws, symlinks=True)
    home.mkdir(parents=True)
    return ws, home


def destroy_workspace(ws, home):
    for p in (ws, home):
        shutil.rmtree(p, ignore_errors=True)


def sandbox_available():
    return shutil.which("bwrap") is not None and shutil.which("prlimit") is not None
