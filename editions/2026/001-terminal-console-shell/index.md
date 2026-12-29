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
Shell (sh, dash or tcsh)
  │
  ▼
Command execution
```

The terminal provides the interactive I/O interface.
The shell interprets commands and launches processes.
The console provides a system-level access facility (not a mandatory stage in every session).

Keep the terminal open and change the shell. What changes is the language that interprets your commands.

- **sh** is the standard shell command. The program behind it depends on the system.
- **dash** is a lightweight implementation of the POSIX shell language. On Debian, it commonly provides `/bin/sh`.
- **tcsh** is an extended C shell. Its syntax differs from the shell language used by `sh` and `dash`.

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

## Same terminal, different syntax

Run these commands in the same terminal, using the shells installed on your system. Each child inherits the same standard input. The first command in each child reports the device, then the shell assigns and prints a variable.

```sh
sh -c 'tty; name=UNIX; echo "$name"'
dash -c 'tty; name=UNIX; echo "$name"'
tcsh -f -c 'tty; set name = UNIX; echo "$name"'
```

Look for the same device path across invocations. It may be a pseudo-terminal such as `/dev/pts/0` or a console device. With redirected input, `tty` may report that standard input is not a terminal.

The difference between `name=UNIX` and `set name = UNIX` comes from the interpreter. The terminal carries both commands unchanged.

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
