# Bet on Echo, prepare for four devices

The "Amazon Device" at Road to re:Invent 2026 is most likely an **Echo with Alexa+ (about 45%), most plausibly an Echo Show**, followed by **Fire TV on Vega OS (about 17%)**, **Bee (about 10%)** and **Ring (about 9%)**, with the remaining fifth spread across robots, legacy AWS hardware, Kindle and surprises. The strongest clue is the request to create an Amazon Developer account: that account unlocks Alexa skills, the Alexa+ `alexa-ai` CLI, Fire TV/Vega and the Ring Developer Portal, and no AWS-branded hardware uses it. The second clue is Amazon's own flagship developer hackathon from August to October 2026, which used exactly four device tracks (Fire TV, Alexa+, Bee, Ring) plus an AWS Builder mini-challenge built around Bedrock, AgentCore, Strands and Kiro ([Devpost](https://amazonappdev2026.devpost.com/)). No public source names the device for November 29, so this is a forecast, not a leak. The practical consequence for the team is that the starter kit already covers Echo well, covers Fire TV thinly, and has nothing for Ring or Bee; the biggest risks on the day are Echo account pairing on venue Wi-Fi, the 8-second Alexa reply limit, Vega's Mac/Linux-only toolchain, and Ring's server-side auth quirks. All four can be de-risked the night before.

## The developer-account hint narrows the field to four platforms

**Season 1 (2025) required no device at all.** Ten teams of five Community Builders and Heroes coded on buses from Los Angeles to Las Vegas with Kiro and at least one AWS service, and the surprise prompt was "develop most useless application for a non-existent problem" ([dev.to](https://dev.to/aws-builders/all-things-kiro-road-to-reinvent-hackathon-experience-2025-21da)). The winning team, ORIK, built a satirical "Maximum Confusion Protocol" MCP server that makes Kiro less productive, and the rubric was Magnificent Impracticality (40 points), Pointless Problem Solving (35) and Entertainment Excellence (25) ([AWS Builder Center](https://builder.aws.com/content/301qStCaTZpI0PEGk7YwyTnl8q7/kiroforge-to-orik-won-dollar100k-building-useless-developer-tool)). Season 2 moves to transparent cubes around the Showcase Theater stage at Caesars Forum, with 30 AWS Heroes in six teams, each anchored by an AWS Developer Advocate, hacking from 12:30 to 4:15 PT with judging at 5:00 ([AWS Builder Center](https://builder.aws.com/content/3MFcsafxIGoeT78kjp7N796PN1Q/road-to-reinvent-2026-what-it-is-and-how-to-watch)). The public pages say nothing about a device, so the device rule, like last year's prompt, is probably a contestant-only twist.

**Most AWS-branded hardware is dead.** DeepLens, DeepComposer, RoboMaker, Panorama, IoT 1-Click and Greengrass V1 are all in full shutdown, WorkSpaces Thin Client is sunsetting, and DeepRacer stopped being a service in 2025 ([AWS full shutdown list](https://docs.aws.amazon.com/general/latest/gr/full_shutdown_services.html); [AWS ML Blog](https://aws.amazon.com/blogs/machine-learning/update-on-the-aws-deepracer-student-portal)). None of them ever used developer.amazon.com. By contrast, a single developer.amazon.com login covers the Alexa+ CLI ([Alexa+ MCP QuickStart](https://developer.amazon.com/docs/alexaplus/add-ons/mcp-toolkit-quickstart.html)), Vega docs and developer mode ([Vega docs](https://developer.amazon.com/docs/vega/2.0/developer-mode)) and Ring's docs and Appstore ([Ring release notes](https://developer.amazon.com/docs/ring/release-notes.html)). The same pattern appeared at re:Invent 2018, when Alexa Hack Day asked for "an Amazon developer account (free), an AWS account and a laptop" ([Alexa Blogs](https://developer.amazon.com/en-US/blogs/alexa/post/17c3452a-34fd-414e-8577-ba56ca64716c/insider-s-guide-to-alexa-at-aws-re-inven)).

### Ranked forecast

| Rank | Device | Probability | Evidence for | Evidence against |
|---|---|---|---|---|
| 1 | **Echo / Alexa+ (incl. Echo Show 8, 11, 16, new Echo Dot)** | **45%** | Developer account is literally required for skills and `alexa-ai`; Alexa+ already runs on Bedrock with Nova and Claude ([All Things Distributed](https://www.allthingsdistributed.com/2025/04/alexa-plus-gets-us-a-step-closer-to-ambient-interfaces.html); [AWS One Amazon Lane](https://aws.amazon.com/solutions/amazon/one-amazon-lane/alexa)); brand-new Echo lineup on Oct 28, 2026 ([About Amazon](https://aboutamazon.com/news/devices/new-alexa-devices-2026)); MCP add-on model fits the agent theme; cheap, general-purpose, good on stage; Alexa has a 10-year re:Invent hackathon history ([Hackster.io 2016](https://www.hackster.io/contests/alexa-reinvent)) | Alexa+ add-on tooling is Preview and possibly partner-gated ([Alexa Partner Summit](https://developer.amazon.com/events/2026-alexa-partner-summit)); voice demos in a loud showcase hall are fragile; Echo setup fails on captive portals |
| 2 | **Fire TV / Vega OS (Fire TV Stick 4K Select, or Echo Show 16 with Fire TV built in)** | **17%** | Vega OS and SDK 2.0 went GA on Oct 29, 2026 with Amazon Devices Builder Tools for AI coding agents ([Amazon Developer blog](https://developer.amazon.com/apps-and-games/blogs/2026/10/vega-2-0-sdk-launch)); top prize tier on Devpost; a big screen reads well on a Jumbotron | Vega installs on Mac/Linux only, not Windows or WSL ([Vega guide](https://developer.amazon.com/apps-and-games/blogs/2026/07/guide-to-building-for-fire-tv-on-vega-os)); first-time setup is heavy for 4 hours; a TV app is a narrower canvas for a surprise prompt |
| 3 | **Bee wearable (Frontier or Eclipse)** | **10%** | Amazon's only consumer device with a re:Invent 2026 workshop ("Turn a Bee wearable into your re:Invent notetaking companion") ([DEV: Amazon Dev News Nov 2](https://dev.to/amazonappdev/amazon-dev-news-vega-20-new-alexa-devices-nov-2-2026-2lfh)); new hardware from Oct 15 at $75 ([TechCrunch](https://techcrunch.com/2026/10/15/amazons-bee-launches-two-new-personal-ai-devices-starting-at-75/)); CLI and MCP access exist ([Bee docs](https://docs.bee.computer/)) | Passive recording of people on a livestream is a privacy headache; no clear tie to a developer.amazon.com account; output is transcripts and to-dos, not a live interaction |
| 4 | **Ring (doorbell or camera)** | **9%** | Ring Developer Portal went GA on Mar 31, 2026, with Ring MCP tooling ([Amazon Developer Community](https://community.amazondeveloper.com/t/launch-announcement-ring-developer-portal-general-availability/28126)); camera snapshots feed Bedrock vision nicely; a "Ring Robotics" announcement landed on Nov 10 ([About Amazon](https://aboutamazon.com/news/devices/alexa-plus-international-launch)) | Needs an active base plan, server-to-server calls only, and possible datacenter-IP allowlisting ([Ring API docs](https://developer.amazon.com/docs/ring/api-documentation.html)); lowest prize tier on Devpost |
| 5 | **Physical-AI robot (robot dog, Unitree, Strands Robots)** | 5% | Physical AI dominates the re:Invent 2026 agenda and the Customer Showcase is the same venue ([AWS Physical AI blog](https://aws.amazon.com/blogs/physical-ai/physical-ai-at-aws-reinvent-2026/)) | Not "Amazon" devices, not tied to a developer.amazon.com account, and the blog says no hardware is handed out |
| 6 | **AWS hardware (DeepRacer, IoT boards such as M5Stack Core2 for AWS)** | 4% | Historical re:Invent favorites; the kit already has `devices/iot/provision.sh` | DeepRacer is now a Solution, Core2 for AWS is "while stock lasts" ([Switch Science](https://www.switch-science.com/collections/m5stackproducts/products/6784)); AWS-account world, not developer-account world |
| 7 | **Kindle (incl. Scribe, Colorsoft)** | 3% | New Kindle family and Kindle+ in Oct 2026 | No developer SDK; only one-way hacks such as Send to Kindle |
| 8 | **Other (Alexa Tablet, Echo Frames, Blink, eero, a mixed bag where each team draws a different device)** | 7% | Game-show staging suits a "draw a device" twist; Alexa Tablets run Android with Google Play ([TechCrunch](https://techcrunch.com/2026/10/08/amazon-unveils-new-alexa-tablets-with-alexa-and-google-play-store-access/)) | No dedicated SDKs for Blink, eero or Frames; tablets would be "any Android app", which weakens the Amazon story |

Two conditional notes matter. If the device turns out to be an **Echo Show 16**, Fire TV skills become relevant too, because that model has Fire TV built in. If teams **draw different devices**, the kit's single adapter contract (`send` and `report`) is the right shape, and the team should be ready to work any of the top four.

## Amazon is pushing ambient agents, and the device is the advert

Amazon's devices chief Panos Panay frames the strategy as "a world [that] starts with ambient devices" with "an intelligence layer that connects it all" ([TechCrunch](https://techcrunch.com/2026/10/15/amazon-devices-chief-panos-panay-sees-a-future-where-ai-devices-replace-the-need-to-use-apps/)). On the developer side, every 2026 move pushes the same idea: Alexa+ became an **MCP client**, so third parties plug in as MCP servers rather than voice-intent skills ([MCP Toolkit overview](https://developer.amazon.com/docs/alexaplus/add-ons/mcp-toolkit-overview)); Bee CLI v0.8.0 added MCP tools ([Dev News Oct 18](https://community.amazondeveloper.com/t/oct-18-2026-bee-frontier-eclipse-lambda-web-functions/29777)); Ring launched with "Ring MCP tooling"; and Vega shipped with AI coding-agent context through Amazon Devices Builder Tools. Meanwhile AWS spent the run-up to re:Invent shipping AgentCore features such as Web Search and Web Answer ([ecorpit.com](https://ecorpit.com/aws-reinvent-2026-keynotes-what-to-watch/)).

This matters for strategy on the day. **The judges will reward a story where the Amazon device is the body and an AWS agent is the brain**, connected through an open protocol (MCP) and built with Kiro. A team that shows a Strands agent on AgentCore Runtime driving the device, with the same tools exposed as an MCP server "ready for Alexa+", tells Amazon's own pitch back to Amazon's executives (Jeff Barr and Swami Sivasubramanian host, with Matt Garman and Julia White on stage) ([AWS livestream page](https://aws.amazon.com/events/reinvent/livestream/)). Last year's winner won with an MCP server, which suggests the panel enjoys a protocol-level joke when it is executed well.

## Per-device setup, latency limits and 4-hour gotchas

The kit's architecture fits every device the same way: the device talks HTTPS to the kit's HTTP API (`POST /events`, `GET /commands`, `POST /ask`), a Lambda handler records the event in DynamoDB and EventBridge, and `/ask` calls the Strands agent on AgentCore Runtime through the `bedrock-agentcore` `InvokeAgentRuntime` call with SigV4. The table compares the four leading devices before the details.

| | Echo / Alexa+ | Fire TV / Vega | Ring | Bee |
|---|---|---|---|---|
| Account | Developer account, same login as the Echo's Amazon account | Developer account | Ring Developer Portal plus a Ring account with base plan | Bee account plus Developer Mode in the Bee app |
| Toolchain | ASK console or `ask-cli`; Alexa+ uses `alexa-ai` CLI (Node 24+) | Vega install script, CLI, Virtual Device, VS Code extension | Plain HTTPS, no official SDK | `@beeai/cli` (npm), local MCP server |
| AWS link | Lambda with ASK trigger, calls `/ask` | App polls `/commands`, posts `/events` | Webhook to API Gateway, Lambda pulls snapshots | Laptop script or agent tool pulls Bee data, pushes to API |
| Hard limit | 8 s per reply; Alexa+ MCP tools under 500 ms | None from Amazon; UI polling cadence | Webhook must return 200 in 5 s | Data is after-the-fact, not live |
| Fallback | Developer Console simulator | Vega Virtual Device or dashboard in the device browser | Simulator or fixture images | Recorded transcript fixture |

### Echo and Alexa+: two paths, pick the classic one for the device

**Path A, classic custom skill (recommended for a physical Echo).** Create a custom skill in the Alexa Developer Console (or `npm install -g ask-cli`, `ask configure`, `ask deploy`), paste the kit's `devices/alexa/interaction_model.json`, deploy `devices/alexa/lambda_function.py` as your own Python Lambda in **us-east-1**, add an Alexa Skills Kit trigger with **skill ID verification**, point the endpoint at the Lambda ARN, and set Test to "Development" ([Host a custom skill as Lambda](https://developer.amazon.com/en-US/docs/alexa/custom-skills/host-a-custom-skill-as-an-aws-lambda-function.html)). Use your own Lambda rather than Alexa-hosted, because an Alexa-hosted backend lives in an Amazon-managed account and needs extra role assumption to reach Bedrock in yours. A community reference architecture does exactly this: a thin skill Lambda forwarding each turn to a Strands agent on AgentCore Runtime (Nova 2 Lite, AgentCore Memory) in us-east-1, deployed with CDK ([alexa-skill-mcp-bridge](https://github.com/KayLerch/alexa-skill-mcp-bridge)).

**The 8-second wall is absolute.** "The skill has eight seconds to return a full response," and progressive responses do not extend it; you get at most five, each capped at 600 characters ([Progressive Response API](https://developer.amazon.com/en-US/docs/alexa/custom-skills/progressive-response-api-reference.html)). Subtract speech recognition, Lambda cold start and two network hops (skill Lambda to API to agent) and the agent has roughly 4 to 5 seconds. The kit's skill Lambda uses a 7-second urlopen timeout, which leaves too little margin; a timeout near 5 seconds with a canned witty fallback line is safer. For slow work, reply immediately ("I'm consulting the committee"), run the agent asynchronously, and deliver the result on the next turn, on an Echo Show screen, or on the dashboard.

**Path B, Alexa+ MCP add-on (pitch material, not the device path).** Install `@alexa-ai/cli`, run `alexa-ai configure` (Login with Amazon), scaffold with `alexa-ai new mcp`, and `alexa-ai deploy` to a development stage, then test in the web simulator ([Alexa+ MCP QuickStart](https://developer.amazon.com/docs/alexaplus/add-ons/mcp-toolkit-quickstart.html)). Setup needs **Node.js 24+, an AWS account with an `alexa-ai` assumed-role profile, and packages from CodeArtifact in us-west-2** ([Alexa+ dev environment setup](https://developer.amazon.com/docs/alexaplus/add-ons/set-up-your-development-environment.html)). The server must speak MCP 2025-11-25 over Streamable HTTP, and **each round trip must stay under 500 ms**, so the MCP tools must be fast lookups, not calls into a slow LLM. Sources disagree on access: the Partner Summit page says Alexa+ for Builders is "available only to select partners" while the quickstart lets any developer account deploy to a development stage. Treat building and simulating as open and getting onto a real Echo as unlikely during the event.

**Echo gotchas that bite in 4 hours.**

| Gotcha | Why it bites | Mitigation |
|---|---|---|
| Captive-portal Wi-Fi | Echo setup does not support captive portals; Amazon recommends 5 GHz, no DFS channels, IPv4 only ([Alexa networking guidance](https://developer.amazon.com/en-GB/docs/alexa/alexa-smart-properties/networking-best-practices.html)) | Bring a travel router or hotspot with a plain WPA2-PSK SSID |
| Account mismatch | Development-stage skills appear only on Echos registered to the developer account's Amazon login | If AWS supplies pre-registered Echos, use beta testing: add tester emails, send the link yourself, and pass all validation tests first ([Skill Beta Testing](https://developer.amazon.com/en-US/docs/alexa/custom-skills/skills-beta-testing-for-alexa-skills.html)) |
| Alexa+ routing | Unverified whether Alexa+ Echos invoke dev-stage custom skills reliably | Always say "open hack kit" explicitly; test this in the first 15 minutes |
| Open Lambda | Until the skill ID is locked, any skill that knows the ARN can spend your Bedrock budget | Enable skill ID verification on the trigger |
| Hall noise | Far-field mics in a loud showcase mishear | Demo with the Developer Console simulator typed input as backup; keep utterances short |
| Account linking | 30 to 60 minutes of OAuth debugging | Skip it; key state on the Alexa `userId` |

### Fire TV and Vega: visible on stage, expensive to set up

Vega apps are React Native 0.83. One install script brings the Vega CLI, SDK, **Vega Virtual Device** and the Vega Studio VS Code extension; verify with `vega --version` and install builds with `vega device install-app`. **Windows and WSL are not supported** ([Vega guide](https://developer.amazon.com/apps-and-games/blogs/2026/07/guide-to-building-for-fire-tv-on-vega-os)). Newer sticks run Vega and will not run Fire OS APKs, so check the model first ([DEV: Amazon Dev News Nov 2](https://dev.to/amazonappdev/amazon-dev-news-vega-20-new-alexa-devices-nov-2-2026-2lfh)). Amazon publishes a `react-native-multi-tv-app-sample` that also runs on the web, plus "five-minute" hello-world starters ([Devpost resources](https://amazonappdev2026.devpost.com/resources)). The kit's `devices/vega/README.md` already sets the right design: the app polls `GET /commands?deviceId=firetv-1` every second, renders `say` and `show` commands full screen, and posts remote presses to `/events` with `askAgent: true`.

There is no Amazon latency limit here, which makes Fire TV the most forgiving device for a slow agent. The traps are setup time (allow 30 to 60 minutes for a first install and first build), Kiro compatibility with the Vega Studio extension (unverified, so plan to use the CLI), and venue networking. Older Fire OS sticks sideload with `adb connect <ip>:5555`, which fails on Wi-Fi with client isolation, so the travel router matters here too. Adding voice through Alexa on Fire TV is a large extra scope and should be skipped. The zero-code fallback is the kit's dashboard URL opened in the device's browser.

### Ring: great camera input, awkward plumbing

Ring's API uses OAuth 2.0, with Ring-initiated account linking recommended; **the auth code is valid for only 60 seconds**, access tokens last about 4 hours, and partner-initiated PKCE is invitation only. It exposes devices, event history, live video (WebRTC/WHEP, RTSPS), MP4 clips and JPEG/PNG snapshots, plus 10 HMAC-signed webhook event types such as motion and button press. **Webhooks must return 200 within 5 seconds**, a webhook URL is required even if you poll, every request needs a `User-Agent` and a `Hardware_Id` UUID or it returns 406, calls are server-to-server only because CORS blocks browsers, **datacenter IPs may need allowlisting by Ring support**, credentials are shown once, and end users need an active base plan ([Ring API docs](https://developer.amazon.com/docs/ring/api-documentation.html)). There is no official SDK; Amazon's starter is `AmazonAppDev/ring-api-helloworld`, and the Devpost track allowed simulators and a free Ring account ([Devpost resources](https://amazonappdev2026.devpost.com/resources)).

The AWS wiring is a webhook into API Gateway that acknowledges immediately, then SQS or async Lambda fetches the snapshot, sends it to a Bedrock vision model through the Strands agent, and writes the verdict to the timeline. The single biggest risk is the datacenter-IP allowlist: if calls from Lambda are blocked, run the Ring client on a laptop (the HTTP adapter pattern) and forward to the API. Test this in the first 15 minutes.

### Bee: easy to read, hard to demo live

Bee setup is `npm install -g @beeai/cli`, then `bee login`, then enable **Developer Mode** in the Bee app; the CLI syncs conversations, facts and to-dos to markdown and doubles as a **local MCP server** ([Bee docs](https://docs.bee.computer/)). The Devpost track required live Bee data from a Bee device or an Apple Watch running Bee ([Devpost](https://amazonappdev2026.devpost.com/)). Bee devices keep transcripts and discard raw audio ([TechCrunch](https://techcrunch.com/2026/10/15/amazon-devices-chief-panos-panay-sees-a-future-where-ai-devices-replace-the-need-to-use-apps/)), which means data arrives after a conversation is processed rather than as a live stream; plan for minutes, not seconds, of lag (this lag is inferred, not documented).

The AWS link runs from the laptop: a small loop calls the CLI, pushes new facts and to-dos to `POST /events`, and lets the agent react. A more elegant version gives the Strands agent a tool that queries the Bee MCP server, but that server runs locally, so AgentCore Runtime cannot reach it without a tunnel. The gotchas are privacy (Bee records bystanders on a public livestream, so tell the cube neighbors and keep transcripts off screen), the Bee Pro subscription for some features, and the fact that a demo needs a pre-recorded fixture in case sync lags. The research did not confirm how Bee developer credentials relate to a developer.amazon.com account.

## Idea patterns that bend to any surprise prompt

The 2025 prompt rewarded absurd ideas executed seriously. The safest strategy is to pre-build a **mechanism** per device and leave the **premise** blank, so the 12:00 kickoff only picks a persona and a punchline. Each pattern below uses the agent for real reasoning (good for "AWS usage and code quality"), fits most prompts by swapping the persona (good for "fit to the prompt"), and produces a visible, audible moment on stage (good for "entertaining presentation").

| Device | Mechanism (pre-build) | How it bends to a prompt | Stage moment |
|---|---|---|---|
| Echo / Echo Show | **Escalating persona agent**: each turn the agent's mood or bureaucracy level rises, stored in AgentCore Memory | "Useless": a doorman who demands three forms of ID to say the time. "Helpful": a coach that gets more intense. "Sustainability": a guilt-tripping energy auditor | Judge speaks; Echo answers in character; Show displays a fake "approval queue" |
| Echo / Echo Show | **Committee of agents**: one utterance fans out to three Strands sub-agents that argue, and a chair agent delivers the verdict asynchronously to the screen | Any decision-shaped prompt becomes a tribunal | Echo says "the committee is deliberating"; verdict lands on the dashboard to applause |
| Fire TV | **Ambient big-screen narrator**: the TV shows what the agent is thinking, polls commands, reacts to remote presses | "Useless": a TV that only shows the plot of the show you are not watching. "Accessibility": live captioning of the room | The Jumbotron mirrors the TV; the audience reads along |
| Fire TV | **Remote as game controller**: D-pad events drive an agent-run game show about the prompt | Every prompt becomes a quiz the agent generates | A judge holds the remote and plays |
| Ring | **Doorbell bouncer**: motion or button press triggers a snapshot, Bedrock vision judges the visitor, the agent issues a verdict to Echo or the dashboard | "Useless": rates your outfit before letting you in. "Safety": describes the package left behind | A teammate rings the doorbell on stage; the verdict appears in seconds |
| Bee | **Conversation re-judge**: the agent reads what the team actually said during the build and produces a report card, minutes, or to-dos nobody asked for | "Productivity": auto-assigns blame for every bug. "Useless": turns small talk into legally binding contracts | The pitch ends with the agent reading out what the presenter promised earlier |
| Any | **MCP-everything**: expose the agent's device tools as an MCP server behind AgentCore Gateway, "Alexa+-ready" | Tells Amazon's own strategy back to the judges | A slide showing the same tool used by Kiro, the agent and an Alexa+ simulator |

Two rules keep these safe. First, keep spoken replies short and push long output to a screen, because the 8-second limit and hall noise punish long speech. Second, give each team member one visible piece (device, agent, infra, story), since the kit's run-of-show notes that judges check each member's role in commit history.

## Starter kit pre-staging and the first 15 minutes

The kit at this repo already provides the agent (`app/agent/`), Nova Sonic voice (`app/voice/`), the device API (`services/device_api/`), adapters (`devices/adapters/`), a classic Alexa skill (`devices/alexa/`), IoT provisioning (`devices/iot/provision.sh`), Fire TV notes (`devices/vega/README.md`), and manual steering files `#device-alexa`, `#device-firetv`, `#device-iot` and `#device-unknown`. The gaps are Ring, Bee and the Alexa+ path. Two inconsistencies are worth fixing before Sunday: `make doctor` checks for Node 20+ while the Alexa+ CLI needs Node 24+, and the kit's run-of-show says 12:00 to 4:00 while the official schedule says hacking runs 12:30 to 4:15 with judging at 5:00 ([AWS Builder Center](https://builder.aws.com/content/3MFcsafxIGoeT78kjp7N796PN1Q/road-to-reinvent-2026-what-it-is-and-how-to-watch)). Confirm the real times at Saturday's Meet and Greet.

### Pre-stage checklist (Saturday night)

**All devices**

| Item | Where in the kit |
|---|---|
| Team stack deployed, `make smoke` green, `/ask` p95 latency measured with the chosen model | `agentcore/`, `scripts/smoke_test.sh` |
| A fast model option (Nova Lite or Micro, Haiku-class) switchable by env var, plus max-token cap for spoken replies | `app/agent/model/load.py` |
| Travel router or phone hotspot, plain WPA2-PSK, 5 GHz plus 2.4 GHz, IPv4, SSID written on a card | Hardware bag |
| Every member signed in at developer.amazon.com, agreement accepted, 2FA phone at hand; Alexa app and Ring app installed on at least two phones | Accounts |
| Backup-video script and canned fallback replies ready per device | `docs/demo-script.md` |

**Echo / Alexa+**

| Item | Where in the kit |
|---|---|
| Skill already created in one member's developer account, Lambda deployed in us-east-1, ASK trigger with skill ID verification, simulator test passing | `devices/alexa/` |
| Lower the agent call timeout to about 5 s with a funny fallback line; add one progressive response | `devices/alexa/lambda_function.py` |
| Beta-test validation checks already passing, so tester invites can go out in minutes if devices are registered to another account | Alexa Developer Console |
| APL `RenderDocument` snippet for Echo Show, or the dashboard-in-Silk fallback | `devices/alexa/`, `web/dashboard/` |
| Optional: `@alexa-ai/cli` installed on one laptop with Node 24 and the `alexa-ai` AWS profile; agent tools exposed as an MCP server for the pitch | New folder, for example `devices/alexa_plus/` |

**Fire TV / Vega**

| Item | Where in the kit |
|---|---|
| Vega SDK installed and `vega --version` passing on at least two Mac or Linux laptops; Virtual Device boots | `devices/vega/README.md` |
| A built and tested Vega app that already polls `/commands` and posts remote presses to `/events`, so game day only changes the UI | New `devices/vega/app/` |
| Amazon Devices Builder Tools context installed in Kiro (not committed) | `docs/KIRO_ADDONS.md` |
| `adb` installed in case the stick is an older Fire OS model | Laptop |

**Ring**

| Item | Where in the kit |
|---|---|
| Ring Developer Portal registration done, credentials stored in a secrets manager (they show only once) | Off-repo |
| A Ring adapter that handles OAuth refresh, adds `User-Agent` and `Hardware_Id`, and fetches snapshots; a webhook route that acks in under 5 s and processes async | New `devices/ring/`, new route in `services/device_api/` |
| A test call from Lambda to Ring to detect datacenter-IP blocking, with a laptop-relay fallback | `devices/adapters/http_adapter.py` pattern |
| An agent tool that sends an image to a Bedrock vision model | `app/agent/tools/` |

**Bee**

| Item | Where in the kit |
|---|---|
| `@beeai/cli` installed, `bee login` done, Developer Mode on, sample export saved as a fixture | New `devices/bee/` |
| A sync loop that turns new facts and to-dos into `POST /events` | New `devices/bee/` |
| A spoken and on-screen privacy line for the pitch | `docs/on-camera.md` |

**Kiro**: add manual steering files `#device-ring` and `#device-bee` modeled on `#device-alexa`, and record each device's measured latency and first-hour lessons in `.kiro/steering/team-memory.md` so every laptop's agent loads them.

### Day-of decision tree (first 15 minutes after the reveal)

| Minute | Question | If yes | If no |
|---|---|---|---|
| 0 to 2 | Which device, which model, and is it pre-registered to an Amazon account? Ask the Developer Advocate for any getting-started link | Note the owner account | Register it to the member whose developer account owns the pre-built skill or app |
| 2 to 4 | Is it **Echo / Echo Show**? | Load `#device-alexa`. Join it to the team router. Say "open hack kit" and confirm the pre-built skill answers. If it does not, start beta invites or switch to the simulator for building | Next row |
| 4 to 6 | Is it **Fire TV**? Check Settings, About: Vega or Fire OS? | Vega: install the pre-built app on the Virtual Device and then the stick. Fire OS: `adb connect` over the router. If neither works by minute 15, open the dashboard in the TV browser | Next row |
| 6 to 8 | Is it **Ring**? | Link the account (60-second auth code), trigger a motion event, confirm the webhook lands and a snapshot downloads from Lambda. Blocked IP: switch to the laptop relay | Next row |
| 8 to 10 | Is it **Bee**? | Pair to a team phone, `bee login`, confirm a fact or to-do appears in the CLI. Start the sync loop. Load the fixture for the demo | Load `#device-unknown` and follow its 60-minute playbook |
| 10 to 15 | Is the prompt clear and does a pre-built mechanism fit it? | Pick one mechanism from the idea table, write the persona and punchline into `.kiro/steering/product.md`, run `game-day-kickoff` | Pick the escalating persona agent; it bends to almost anything |

The hard rule from the kit's run-of-show still applies: if the real device is not answering by the first checkpoint, drop to the simplest pipe (HTTP adapter on a laptop, dashboard on the device's browser) and keep building the story.

## Conclusion

The forecast is less important than the preparation it implies. Echo is the single best bet, but at 45% it is still more likely than not that the device is something else, and the kit is thin exactly where the remaining probability sits. The cheapest insurance is not more Alexa code but a measured agent latency, a travel router, Vega installed on two Mac or Linux laptops, and stubbed Ring and Bee adapters, all done before Sunday.

The deeper insight is that every Amazon device platform converged on MCP in 2026, and AgentCore is AWS's place to host agents and tools. A team that treats the device as a thin skin over one Strands agent, with tools exposed as MCP, can switch devices in minutes and can tell the judges Amazon's own ambient-agent story. That flexibility, plus a premise funny enough to survive a 60-second pitch, is what last year's winner had and what this year's surprise prompt will reward.
