# On camera: keep secrets off the livestream

Every screen is livestreamed and recorded for the full 4 hours, and you won't have external monitors. Treat your laptop screen as public.

## Never on screen

- AWS access keys, session tokens, or `~/.aws/credentials`. Sign in with `aws login` (add `--profile <name>` for a named profile) off camera, and never `aws configure` with keys while live.
- `.env.local`, `env`, `printenv`, `set`, or `export` output. Don't `cat` any env file.
- Your full AWS account ID. `make doctor` masks it. Don't run `aws sts get-caller-identity` raw.
- Amazon Developer console pages that show client secrets, skill credentials, or Login with Amazon keys.
- Device certificates or private keys in `devices/iot/certs/`.
- Password managers, email, Slack, and personal notifications. Turn on Do Not Disturb before 12:00, use the organizers' approved wallpaper, and close personal files and folders.
- The device API URL in a slide or a big terminal font. The API is unauthenticated, so anyone watching could send it requests.

## Do this instead

- Before 12:00, sign in to every console and CLI you need (AWS, the Amazon Developer Console, GitHub, Kiro) off camera, then close those tabs.
- Before you open a terminal, run `clear`. Keep one terminal for the demo and nothing else in its scrollback.
- If a secret flashes on screen, say so out loud right away. The infra owner rotates it (deactivate the key, reissue the cert), and we keep going.
- Before every push, the `make secrets` scan runs, so don't skip the pre-commit hook.
- For the demo, show the dashboard and the device, not terminals.

## Kiro

The role agents already deny reading `.env*` files and anything under `certs/`. Don't approve a tool call that prints environment variables or credentials, even if the agent asks for one to debug.
