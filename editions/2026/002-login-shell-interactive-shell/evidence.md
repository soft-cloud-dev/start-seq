# Evidence — START SEQ / 002: Login Shell or Interactive Shell?

## 1. Authoritative References

- **IEEE Std 1003.1-2024 (POSIX.1-2024)** — *Shell and Utilities* (`sh`, `ENV` variable). Specifies that an interactive POSIX `sh` expands `ENV` (when set and not running with elevated privileges) and executes commands from the resulting pathname; non-interactive shells do not process `ENV`.
- **`SH(1)`** (macOS 27.2, February 8, 2019) — Lists `/etc/profile` and `$HOME/.profile` under `FILES` and documents macOS `/bin/sh` re-execing via `/private/var/select/sh`.
- **`BASH(1)`** (GNU Bash-3.2, 2006 September 28, `INVOCATION`) — Defines:
  - **Login shell:** First character of `argv[0]` is `-`, or started with `--login` / `-l`. Reads `/etc/profile` and login profile files.
  - **Interactive shell:** Started without non-option arguments and without `-c` when stdin and stderr are connected to terminals (`isatty(3)`), or started with `-i`; `$-` includes `i`.
  - **POSIX mode (`--posix` or invoked as `sh`):** Interactive shells expand `ENV` and execute the referenced file; non-interactive shells do not.

---

## 2. Observed Environment

- **Operating System:** `macOS 27.2.1` (`BuildVersion: 26B131`, `Darwin 27.2.0 arm64` — re-verified verbatim via `sw_vers` and `uname -srm`)
- **System `/bin/sh` mapping:** `/private/var/select/sh -> /bin/bash`
- **Shell version (`/bin/sh --version`):** `GNU bash, version 3.2.57(1)-release (arm64-apple-darwin26)`

---

## 3. Verified Controlled 4-Mode Probe Output

Executed locally against `/bin/sh` with a temporary `$HOME/.profile` (`echo "PROFILE_LOADED: flags=$-"`) and temporary `$ENV` (`echo "ENV_LOADED: flags=$-"`):

```text
1) Non-interactive non-login (-c):
ran -c: flags=hBc
2) Interactive non-login (-i -c):
ENV_LOADED: flags=himBHc
ran -i -c: flags=himBHc
3) Non-interactive login (-l -c):
PROFILE_LOADED: flags=hBc
ran -l -c: flags=hBc
4) Interactive login (-l -i -c):
PROFILE_LOADED: flags=himBHc
ENV_LOADED: flags=himBHc
ran -l -i -c: flags=himBHc
```

Observations:
1. `-c` (non-interactive, non-login) skips both `~/.profile` and `$ENV` (`flags=hBc`, no `i`).
2. `-i -c` (interactive, non-login) loads `$ENV` (`ENV_LOADED`; `i` present in `$-`) and skips `~/.profile`.
3. `-l -c` (non-interactive login) loads `~/.profile` (`PROFILE_LOADED`, directly proving login mode) while `i` is absent from `$-` (`flags=hBc`), proving `-l` is independent of `-i`.
4. `-l -i -c` (interactive login) on macOS `/bin/sh` (GNU Bash 3.2.57) loads **both** `~/.profile` and `$ENV`.

---

## 4. Cross-Implementation Caveats

- **Interactive login + `$ENV`:** Behavior diverges across `sh` implementations:
  - `dash` and macOS `/bin/sh` (Bash 3.2.57) read `/etc/profile`, `~/.profile`, and `$ENV` in interactive login mode.
  - Newer `bash` (e.g., GNU Bash 5.2 invoked as `sh`) reads profile files in interactive login mode without loading `$ENV` (loading `$ENV` only in interactive non-login POSIX mode).
- **Non-POSIX shells:** Native `bash` uses `~/.bash_profile` / `~/.bashrc`; `zsh` uses `~/.zshenv` / `~/.zprofile` / `~/.zshrc`; `csh`/`tcsh` use their own startup files.
- **Decorative signature:** `(͡ ° ͜ʖ ͡ °) sh-3.2$` in `index.md` and `diagram.svg` is a recurring START SEQ editorial signature, not command output.
