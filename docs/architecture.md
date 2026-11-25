# Architecture

```mermaid
flowchart LR
  D[Amazon device] -- HTTPS events --> API[HTTP API + Lambda]
  D -- MQTT --> IOT[AWS IoT Core]
  IOT -- topic rule --> API
  API --> DDB[(DynamoDB)]
  API --> EB[Amazon EventBridge]
  API -- invoke --> RT[Strands agent on\nAgentCore Runtime]
  RT <--> MEM[AgentCore Memory]
  RT --> BR[Amazon Bedrock]
  RT -- device_send --> IOT
  RT -- device_send --> DDB
  DDB --> DASH[Dashboard on\nCloudFront + S3]
```

## AWS services and why

| Service | Its one job |
|---|---|
| Amazon Bedrock AgentCore Runtime | Hosts the Strands agent with fast, isolated, scale-to-zero sessions |
| Amazon Bedrock | The model the agent reasons with (and Nova Sonic for live voice) |
| AgentCore Memory | Remembers people and past sessions (semantic + episodic) |
| AWS IoT Core | Pushes agent commands to devices instantly and ingests device telemetry |
| Amazon API Gateway + AWS Lambda | One HTTPS door for any device, the Alexa skill and the dashboard |
| Amazon DynamoDB | Live timeline and per-device command queues |
| Amazon EventBridge | Every device event and agent action as an event other services can react to |
| Amazon CloudFront + S3 | Serves the live dashboard judges watch |
| AWS CDK + AgentCore CLI | Everything above as code, deployed in one command |

> Game day: run the `update-architecture` skill so this only lists what we actually use.
