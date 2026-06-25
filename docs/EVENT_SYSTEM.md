# Event Bus System

ForgeAI integrates an event-driven subscriber-publisher system (`EventBus`) to handle notification routing and asynchronous integration across the software development organization.

---

## 1. Event Coordination Pattern

The system acts as a message broker allowing agents or workflow nodes to publish signals about key stage transitions without knowing who consumes them.

```mermaid
graph LR
    Agent[Agent execution] -->|publish| EventBus((EventBus))
    EventBus -->|dispatch| Subscriber1[Log Subscriber]
    EventBus -->|dispatch| Subscriber2[Memory Record Logger]
    EventBus -->|dispatch| Subscriber3[External Notification Service]
```

---

## 2. Transition Events & Payloads

The system broadcasts five primary events:

### `TaskCreated`
- **Trigger**: Published by the CEO node when the initial product vision is finalized.
- **Payload**:
  ```json
  {
    "idea": "Build a College Event Management Platform",
    "vision": {
      "title": "College Event Management Platform",
      "vision_statement": "...",
      "target_audience": ["Students", "Faculty"]
    }
  }
  ```

### `ArchitectureApproved`
- **Trigger**: Published by the Software Architect node when the tech stack and database schema proposals compile successfully.
- **Payload**:
  ```json
  {
    "idea": "Build a College Event Management Platform",
    "adr": {
      "decision": "Initial architecture proposal",
      "patterns": ["MVC", "Clean Architecture"],
      "tech_stack": {
        "frontend": "React",
        "backend": "FastAPI",
        "database": "PostgreSQL"
      }
    }
  }
  ```

### `ReviewCompleted`
- **Trigger**: Published by the Code Reviewer agent after scanning blueprints for SOLID violations and technical debt concerns.
- **Payload**:
  ```json
  {
    "idea": "...",
    "report": {
      "architecture_violations": [],
      "technical_debt_concerns": ["Missing cache abstraction layer."]
    }
  }
  ```

### `QACompleted`
- **Trigger**: Published by the QA Engineer when test plans and unit check matrices are generated.
- **Payload**:
  ```json
  {
    "idea": "...",
    "plan": {
      "test_strategy": "Manual & Unit test validation",
      "unit_test_plan": ["Verify SSO Auth login paths."]
    }
  }
  ```

### `ReleasePrepared`
- **Trigger**: Published by the Release Planning agent when rollback checklists and semver changes compile.
- **Payload**:
  ```json
  {
    "idea": "...",
    "release": {
      "version": "1.0.0",
      "changelog": "Initial release features."
    }
  }
  ```

---

## 3. Subscribing to Events

Subscriptions are configured during workspace startup in `forgeai/workflows/execution_flow.py`:

```python
from forgeai.services.di import container

# Subscribe a listener callback
def log_on_event(data):
    print("Received event with data:", data)

container.event_bus.subscribe("TaskCreated", log_on_event)

# Publish an event
container.event_bus.publish("TaskCreated", {"idea": "custom idea"})
```
