# Instagram Carousel — START SEQ / 002

- **Dimensions:** `1080 × 1350` (5-slide carousel)
- **Visual language:** `JetBrains Mono` monospace typography, `#0B0F19` surface, `#E8ECF4` primary foreground, `#A3ADBF` secondary text, `#A3F5C8` accent (`triskelion` HC dark from `identity-system` `1.0.0-rc.4`; `templates/instagram.svg`)
- **Recognition:** Consistent header/footer frame without requiring a logo

## Slides

| Slide | Content |
| ----- | ------- |
| 01 | `⊂(◉‿◉)つ — Login shell or interactive shell?` |
| 02 | `Login Shell ≠ Interactive Shell` |
| 03 | Orthogonal startup diagram (`Login → /etc/profile, ~/.profile` vs `Interactive (in sh) → $ENV`; login+interactive varies by shell) |
| 04 | 4-mode probe: `HOME=$TMPH sh -l -c` prints `PROFILE_LOADED` without `i`; `sh -i -c` prints `ENV_LOADED` with `i` |
| 05 | Two independent flags, four invocation modes — `EOF / 002` |
