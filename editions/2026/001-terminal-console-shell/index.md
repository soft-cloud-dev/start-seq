⊂(◉‿◉)つ — Terminal, console or shell?

 START SEQ / 001
────────────────────────────
UNIX · INTERFACE · ARCHITECTURE

What sits between your keyboard and the command you execute?

```text
User
  │
  ▼
Terminal emulator
  │
  ▼
PTY / TTY
  │
  ▼
Shell
  │
  ▼
Command execution
```

The terminal provides the interactive I/O interface.
The shell interprets commands and launches processes.
The console provides a system-level access facility (not a mandatory stage in every session).

Three concepts. Different responsibilities.

(͡ ° ͜ʖ ͡ °) sh-3.2$

────────────────────────────
EOF / 001

#UNIX #Shell #SystemsEngineering

The system console is a system-level terminal or access facility rather than a mandatory stage in every user session. `(͡ ° ͜ʖ ͡ °) sh-3.2$` is a decorative series signature, not observed command output. Shell startup and initialization are covered separately in START SEQ / 002. The Apple symbol (``) is reserved for macOS-specific episodes.

---

## Reproducible Inspection

Inspect the terminal device (`tty`) and shell process attached to your current session:

```sh
# 1. Print the terminal device path attached to standard input
tty

# 2. Inspect the current shell process and its controlling terminal
ps -p $$ -o pid,comm,tty

# 3. Inspect a newly invoked instance of your system's sh (inspects the child sh, not the parent shell)
sh -c 'echo "subshell argv0=$0 pid=$$ flags=$-"'
```

On a terminal-backed session, `tty` reports a pseudo-terminal device path (for example `/dev/ttys000` on macOS, or `/dev/pts/0` on Linux), separating the terminal interface from the shell process interpreting commands.

---

## Companion Files

- [Diagram](./diagram.svg)
- [Technical Evidence](./evidence.md)
- [Publication Metadata](./metadata.yml)
- Social adaptations:
  - [LinkedIn](./social/linkedin.md)
  - [X.com](./social/x.md)
  - [Facebook](./social/facebook.md)
  - [Instagram](./social/instagram.md)
