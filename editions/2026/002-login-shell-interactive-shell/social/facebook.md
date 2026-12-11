⊂(◉‿◉)つ — Why does a command work in your terminal, but fail in cron?

START SEQ / 002

A shell can start in login mode, interactive mode, both, or neither.

Login mode loads session-wide files like `/etc/profile` and `~/.profile`.
Interactive mode loads interactive configuration (`$ENV` in POSIX `sh`, or `~/.bashrc` in `bash`).

A script launched from your terminal inherits your exported environment, but `cron`, CI jobs, and `ssh host cmd` usually run as non-login, non-interactive shells — skipping the startup files your terminal loaded.

One technical concept every day.
