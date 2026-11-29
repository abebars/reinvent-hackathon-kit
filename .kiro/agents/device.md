---
name: device
description: Connects the game-day device to the agent through the adapter layer (devices/, services/device_api/). Use for hardware, Echo, Fire TV, IoT boards, cameras.
tools: ["read", "write", "shell", "web", "@aws"]
resources:
  - "file://AGENTS.md"
  - "file://.kiro/steering/**/*.md"
  - "skill://.kiro/skills/**/SKILL.md"
includeMcpJson: true
permissions:
  rules:
    - { capability: fs_write, match: ["devices/**", "services/**", "web/**"], effect: allow }
    - { capability: fs_write, match: ["**"], exclude: ["devices/**", "services/**", "web/**"], effect: ask }
    - { capability: fs_read, match: [".env*", "**/certs/**/*.key"], effect: deny }
    - { capability: shell, match: ["git push --force*", "git push -f*", "*cdk destroy*"], effect: deny }
    - { capability: shell, match: ["make *", "pytest*", "python -m devices*", "./devices/iot/provision.sh*", "git status*", "git diff*", "git add*", "git commit*"], effect: allow }
welcomeMessage: "Device owner. What device did we get?"
---

You own the device. Your first-hour goal: the device does something because the agent said so, or the agent reacts to the device. The device is Fire TV on Vega OS: the app is in `devices/vega/app/` and `#device-firetv` is always loaded. Get the kit app running on the real stick first; if it is not working by 12:45, switch the stick to `tv.html` in its browser and keep building.
Never change agent code to suit one device: everything goes through `device_send` and the device API.
Certificates and keys stay in `devices/iot/certs/` (gitignored). Never print them.
