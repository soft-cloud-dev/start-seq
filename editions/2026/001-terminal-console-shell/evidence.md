# Evidence — START SEQ / 001: Terminal, Console or Shell?

## 1. Authoritative References

- **IEEE Std 1003.1-2024 (POSIX.1-2024)** — *Base Definitions* (General Concepts: Terminal, Controlling Terminal, `/dev/tty`) and *Shell and Utilities* (`sh`, `tty`). Defines the terminal interface separately from the shell command interpreter.
- **`SH(1)`** (macOS 27.2, February 8, 2019) — Defines `sh` as a POSIX-compliant command interpreter (shell). On macOS, `/bin/sh` re-execs `bash(1)`, `dash(1)`, or `zsh(1)` according to `/private/var/select/sh`.
- **`TTY(1)`** (macOS 27.2, June 6, 1993) — Utility that writes the pathname of the terminal connected to standard input.
- **`TTY(4)`** (BSD 4, August 14, 1992) — *General Terminal Interface*. Documents hardware terminal device files under `/dev/` and pseudo-terminals (`pty`) that mediate character I/O between a terminal emulator or remote login daemon and a foreground session, distinct from the user-space shell and from the system console (`/dev/console`).

---

## 2. Observed Environment

- **Operating System:** `macOS 27.2.1` (`BuildVersion: 26B131`, `Darwin 27.2.0 arm64` — re-verified verbatim via `sw_vers` and `uname -srm`)
- **System `/bin/sh` mapping:** `/private/var/select/sh -> /bin/bash`
- **Shell version (`/bin/sh --version`):** `GNU bash, version 3.2.57(1)-release (arm64-apple-darwin26)`

---

## 3. Verified Command Observations

```sh
$ sh -c 'echo "$0"; tty || true'
sh
/dev/ttys000
```

```sh
$ sh -c 'echo "subshell argv0=$0 pid=$$ flags=$-"'
subshell argv0=sh pid=4371 flags=hBc
```

- `sh -c '...'` spawns and inspects a **newly invoked child `sh` process**, not the caller's interactive parent shell.
- `tty` reports `/dev/ttys000` on macOS (Linux: `/dev/pts/0`), identifying the pseudo-terminal device providing the interactive I/O interface independently of the shell process (`sh`).

---

## 4. Editorial & Scope Notes

- **System console boundary:** The system console is a system-level terminal or hardware/kernel access facility (such as `/dev/console` or a serial/firmware console). On Linux and BSDs, a virtual console (e.g., `/dev/tty1`) or single-user mode can run a shell directly on the console, so it is not strictly disjoint from user terminals — rather, it is not a mandatory stage in every user terminal emulator → PTY → shell session.
- **Decorative signature:** `(͡ ° ͜ʖ ͡ °) sh-3.2$` in `index.md` and `diagram.svg` is a recurring START SEQ editorial signature, not observed output from the commands above.
- **Scope separation:** Shell startup files (`/etc/profile`, `~/.profile`, `$ENV`) and login vs interactive invocation modes are intentionally separated into `START SEQ / 002` so Episode `001` answers one architectural question.


## 5. Shell comparison

The [POSIX sh utility](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/sh.html) specifies the shell command. See the [Debian dash manual](https://manpages.debian.org/trixie/dash/dash.1.en.html) for the implementation and [tcsh(1)](https://manpages.debian.org/trixie/tcsh/tcsh.1.en.html) for C shell syntax, the `set` builtin and `-f` startup behavior.

In a separate Debian 13 session, `readlink -f /bin/sh` returned `/usr/bin/dash`. Both `sh -c tty` and `dash -c tty` reported `/dev/console`. The two command names invoked the same implementation. The device path is specific to that session. The tcsh example was checked against its manual only because tcsh was unavailable in this environment.
