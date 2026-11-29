# Ghost Channels: architecture

![Ghost Channels architecture](img/ghost-channels-architecture.png)

## The flow, step by step
1. **Hear.** A judge says "Spirits, ..." near the Bee. The Bee CLI streams the line to `bee_adapter.py` on the team laptop, which keeps only wake-phrase lines and posts them to `POST /events`. Backup: the typed or Nova Sonic question page posts to the same route.
2. **Store and route.** API Gateway -> device API Lambda writes the event to DynamoDB and calls `ask_agent` on AgentCore Runtime with a stable session id.
3. **Think.** The Strands router agent picks the ghost, reads its grudges and "who said what" from AgentCore Memory, and writes the line with the Bedrock model.
4. **Show and speak.** `device_send` queues `show` / `theme` commands in DynamoDB; the Fire TV polls `GET /commands` every second and renders the ghost card. Polly speaks the line in that ghost's voice.
5. **Possess (the AWS beat).** The ghost calls `possess_remote` through AgentCore Gateway. Policy (Cedar) DENIES it until the `consent` tool returned true in this session; the TV shows the DENY and request id. After "Spirits, you may enter", the same call is ALLOWED and the tools Lambda queues `nudge_cursor` / `flicker` for the TV.
6. **Fight back.** The judge's D-pad presses go to `POST /events` as `remote.press` and always win over the ghost's nudges.

## Mermaid source
```mermaid
flowchart LR
  subgraph ROOM["On stage"]
    BEE["Amazon Bee<br/>(the ear)<br/>wake phrase: Spirits, ..."]
    JUDGE(("Judge"))
    REMOTE["Fire TV remote<br/>D-pad / OK / Back"]
    TV["Fire TV, Vega OS<br/>(the stage)<br/>ghost cards, radar, cursor"]
    SPK["Speaker<br/>ghost voices"]
    FALL["Fallback page<br/>typed or Nova Sonic question"]
  end

  subgraph LAPTOP["Team laptop"]
    BCLI["Bee CLI stream"] --> BAD["bee_adapter.py<br/>filters wake phrase"]
  end

  subgraph AWS["AWS"]
    APIGW["API Gateway<br/>POST /events, GET /commands"]
    LAMBDA["Device API Lambda"]
    DDB[("DynamoDB<br/>timeline + command queue")]
    subgraph AC["Bedrock AgentCore"]
      RT["Runtime: Strands router agent<br/>picks the ghost, writes the line"]
      MEM[("Memory<br/>grudges + who said what")]
      GW["Gateway<br/>tools: possess_remote, consent"]
      POL{"Policy (Cedar)<br/>possess_remote DENIED<br/>until consent == true"}
    end
    BR["Bedrock model<br/>3 ghost personas"]
    POLLY["Amazon Polly<br/>one voice per ghost"]
    TOOLS["Tools Lambda<br/>queues nudge_cursor / flicker"]
  end

  JUDGE -- speaks --> BEE --> BCLI
  JUDGE -. backup .-> FALL --> APIGW
  BAD --> APIGW --> LAMBDA --> DDB
  LAMBDA -- ask_agent --> RT
  RT <--> MEM
  RT --> BR
  RT -- device_send show/theme --> DDB
  RT --> POLLY --> SPK
  RT -- tool call --> GW --> POL
  POL -- ALLOW --> TOOLS --> DDB
  POL -- DENY + request id --> RT
  DDB -- poll 1 s --> TV
  JUDGE -- fights back --> REMOTE --> TV -- remote.press --> APIGW
```
