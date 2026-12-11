⊂(◉‿◉)つ — Terminal, console or shell?

START SEQ / 001

These three terms are often used interchangeably, although they represent distinct architectural boundaries in Unix systems.

A terminal (or terminal emulator paired with a PTY/TTY device) handles interactive input and output.
A shell is the user-space command interpreter that reads from that terminal and launches processes.
A console is a system-level terminal or access facility for host administration and kernel messages — not a mandatory stage in every session (though on Linux and BSDs, a virtual console or single-user mode can run a shell directly on it).

Understanding where the terminal ends and the shell begins explains why line editing, signal delivery (Ctrl-C), pseudo-terminal allocation over SSH, and process execution behave differently across local sessions, remote shells, and non-interactive automation.

Small distinctions. Significant engineering consequences.

#UNIX #SoftwareArchitecture #SystemsEngineering
