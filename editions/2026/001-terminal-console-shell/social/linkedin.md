⊂(◉‿◉)つ — Terminal, console or shell?

START SEQ / 001

You open a terminal, type name=UNIX and press Enter. It works in dash. A colleague using tcsh needs to type set name = UNIX instead. What changed?

The shell interprets the assignment. The terminal handles input and output. You can switch shells in the same terminal window and keep the same device.

There’s another detail worth checking before you debug a script. The command sh can start different programs on different systems. On the Debian system we tested, /bin/sh resolves to dash. On the macOS system documented in this episode, it selects Bash. Both accept the first assignment. The C shell family, including tcsh, uses the second form.

Try running tty before and after starting another shell in the same window. Then run ps -p $$ -o pid,comm,tty to see which process is interpreting your commands.

Where does the console fit? It provides system-level access and can host a shell itself. An ordinary terminal window can run a shell without going through the system console.

#UNIX #Shell #SystemsEngineering
