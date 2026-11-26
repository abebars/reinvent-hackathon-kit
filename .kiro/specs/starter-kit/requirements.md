# Requirements: hackathon starter kit

## Introduction

A team assigned on the morning of the event must be able to build an agent that controls an unknown Amazon device, on AWS, within a 4-hour build window, live on camera. The kit removes all setup work and leaves only the idea.

## Requirements

### 1. Agent core
**User story:** As a builder, I want a working Strands agent on AgentCore Runtime, so that game day starts with tools, not setup.
- WHEN a prompt is sent to the runtime THEN the agent SHALL reply using a Bedrock model and AgentCore Memory.
- WHEN a new tool is added to `ALL_TOOLS` THEN both the text agent and the voice agent SHALL be able to call it.

### 2. Device agnostic
**User story:** As the device owner, I want one adapter contract, so that any device connects without changing agent code.
- WHEN the agent calls `device_send` THEN the command SHALL be delivered by queue (HTTP polling) and MQTT.
- WHEN a device posts an event with `askAgent` THEN the agent SHALL respond and the reply SHALL appear on the timeline.

### 3. Visible to judges
**User story:** As a judge, I want to see what the agent is doing, so that I can score implementation quality.
- WHEN any event or command occurs THEN the dashboard SHALL show it within 2 seconds.

### 4. Safe to make public
- The repo SHALL contain no secrets; a scan SHALL run in CI and before commits.

### 5. Fast for strangers
- A new teammate SHALL get an agent in Kiro that knows the stack, rules and their role from steering, skills and role agents.
