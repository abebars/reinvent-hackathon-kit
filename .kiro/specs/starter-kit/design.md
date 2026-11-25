# Design: hackathon starter kit

```mermaid
flowchart LR
  D[Device\nEcho / Fire TV / board / camera] -- HTTPS events --> API[HTTP API + Lambda\nservices/device_api]
  D -- MQTT hackkit/events/id --> IOT[IoT Core rule]
  IOT --> API
  API -- store --> DDB[(DynamoDB\ntimeline + command queues)]
  API -- publish --> EB[EventBridge bus]
  API -- invoke --> RT[AgentCore Runtime\nStrands agent]
  RT <--> MEM[AgentCore Memory]
  RT -- reason --> BR[Amazon Bedrock model]
  RT -- device_send --> DDB
  RT -- device_send --> IOTD[IoT Core\nhackkit/commands/id]
  IOTD --> D
  DDB -- GET /commands --> D
  DDB -- GET /events --> DASH[Dashboard\nCloudFront + S3]
```

- One CDK stack (`agentcore/cdk`) owns everything; AgentCore resources are declared in `agentcore/agentcore.json`.
- Commands go to two channels so either a polling or a push device works; the queue is the source of truth.
- The dashboard polls `GET /events` every second; no WebSocket infrastructure to break.
- Voice runs on the laptop (`app/voice`) with Nova Sonic and the same tools; cloud voice is a stretch skill.
