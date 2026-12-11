⊂(◉‿◉)つ — Login shell or interactive shell?

START SEQ / 002

One of the most common sources of "it works in my terminal, but fails in cron or CI" is assuming that login and interactive shells are the same mode.

A script run directly from your terminal inherits your exported environment (including `PATH`). Jobs launched by `cron`, CI runners, or `ssh host cmd` do not — they typically start as non-login, non-interactive shells and skip startup files.

Login and interactive are independent properties:
- Login mode (`-l` or `argv[0]` starting with `-`) loads session-level profile files (`/etc/profile`, `~/.profile`).
- Interactive mode (`-i` or terminal-attached stdin/stderr, reflected by `i` in `$-`) loads interactive configuration (`$ENV` in POSIX `sh`; `~/.bashrc` in `bash`). Note that whether an interactive login `sh` also loads `$ENV` varies across implementations (`dash` vs newer `bash` invoked as `sh`).

Knowing which startup files run in each of the four invocation combinations eliminates brittle `PATH` workarounds and environment drift.

Two independent flags. Four invocation modes.

#UNIX #Shell #SystemsEngineering
