⊂(◉‿◉)つ — Login shell or interactive shell?

 START SEQ / 002
────────────────────────────
UNIX · SHELL · INITIALIZATION

Which startup files run before your shell executes its first command?

```text
                  Shell (POSIX sh)
                        │
         ┌──────────────┴──────────────┐
         │                             │
    Login mode                  Interactive mode
         │                             │
         ▼                             ▼
  /etc/profile                  $ENV (non-login sh;
  ~/.profile                    login+interactive varies)
```

Login mode controls session-level initialization (`/etc/profile`, `~/.profile`).
Interactive mode controls prompt and interactive startup (`$ENV` in POSIX `sh`, `~/.bashrc` in `bash`).
The two properties are independent: a shell can be both, either, or neither.

Two independent flags. Four invocation modes.

(͡ ° ͜ʖ ͡ °) sh-3.2$

────────────────────────────
EOF / 002

#UNIX #Shell #SystemsEngineering

Startup behavior varies by implementation: in `dash` and macOS `/bin/sh` (Bash 3.2.57), an interactive login shell reads both profile files and `$ENV`; in newer `bash` (e.g., 5.2) invoked as `sh`, interactive login reads profile files without `$ENV`. `(͡ ° ͜ʖ ͡ °) sh-3.2$` is a decorative series signature, not observed output. The Apple symbol (``) is reserved for macOS-specific episodes.

---

## Reproducible Inspection

Use a temporary `HOME/.profile` and `$ENV` probe to observe all four invocation combinations independently:

```sh
TMPH=$(mktemp -d /tmp/startseq-home.XXXXXX)
TMPENV=$(mktemp /tmp/startseq-env.XXXXXX)
printf 'echo "PROFILE_LOADED: flags=$-"\n' > "$TMPH/.profile"
printf 'echo "ENV_LOADED: flags=$-"\n' > "$TMPENV"

# 1. Non-interactive, non-login (-c): skips both ~/.profile and $ENV
HOME="$TMPH" ENV="$TMPENV" /bin/sh -c 'echo "ran -c: flags=$-"'

# 2. Interactive, non-login (-i -c): loads $ENV, 'i' present in $-
HOME="$TMPH" ENV="$TMPENV" /bin/sh -i -c 'echo "ran -i -c: flags=$-"'

# 3. Non-interactive login (-l -c): loads ~/.profile (proves login mode), 'i' absent from $-
HOME="$TMPH" ENV="$TMPENV" /bin/sh -l -c 'echo "ran -l -c: flags=$-"'

# 4. Interactive login (-l -i -c): loads ~/.profile; whether $ENV also loads depends on the sh implementation
HOME="$TMPH" ENV="$TMPENV" /bin/sh -l -i -c 'echo "ran -l -i -c: flags=$-"'

rm -rf "$TMPH" "$TMPENV"
```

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
