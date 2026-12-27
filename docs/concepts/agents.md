# Agents

## Overview

MART agents represent individual simulation capabilities. Each agent performs a specific, explicitly configured task and reports structured output back to the orchestration layer.

The agent implementations in this repository are defensive simulation components. They operate on supplied data and do not perform network scanning, credential use, command execution, vulnerability exploitation, or remote system access unless such behavior is implemented and authorized separately.

## Agent Base Class

All concrete agents inherit from `BaseAgent`.

`BaseAgent` provides:

- A unique `agent_id`.
- A thread-safe agent state.
- A standardized `execute(context)` lifecycle.
- Context and agent identifier validation.
- Standardized `AgentBehaviorResult` output.
- Exception handling that changes the agent state to `FAILED`.

An agent can be in one of the following states:

- `IDLE`: Ready and awaiting execution.
- `READY`: Prepared for execution.
- `RUNNING`: Currently executing.
- `COMPLETED`: Execution finished successfully.
- `FAILED`: Execution raised an exception.
- `DISABLED`: The agent is unavailable for the scenario.

## Execution Context

Agents receive an `AgentContext` containing:

- `agent_id`: Identifier matching the agent instance.
- `scenario_id`: Identifier for the active simulation scenario.
- `target`: The target or target group represented by the scenario.
- `parameters`: Explicitly supplied input data.

The context parameters are copied and protected after creation. Concrete agents must validate their required parameters and raise clear errors when inputs are missing or malformed.

## Built-in Agents

### ReconAgent

`ReconAgent` processes supplied reconnaissance observations.

It:

- Accepts an observations list or tuple.
- Requires each observation to be a mapping.
- Requires every observation to be non-empty.
- Normalizes observations for downstream components.
- Reports the observation count and supplied-data execution mode.

It does not scan networks or verify real-world vulnerabilities.

### DiscoveryAgent

`DiscoveryAgent` extracts and groups assets from supplied observations.

It:

- Accepts an observations list or tuple.
- Requires a non-empty `asset` field in every observation.
- Groups observation indexes by asset identifier.
- Reports discovered assets and their observation counts.

It does not discover assets through network activity or verify that an asset exists in a real environment.

### ValidationAgent

`ValidationAgent` validates the structure and consistency of supplied asset observations.

It:

- Requires an observations list or tuple.
- Checks that observations are mappings.
- Checks that observations contain a non-empty `asset` identifier.
- Reports validated and invalid observation counts.
- Provides reasons for structural validation failures.

Its scope is input validation only. It does not test vulnerabilities or verify security exposure.

### LateralMovementAgent

`LateralMovementAgent` models lateral movement paths from supplied relationship data.

It:

- Accepts a relationships list or tuple.
- Requires each relationship to be a mapping.
- Requires non-empty `source` and `destination` identifiers.
- Produces a list of simulated movement paths.
- Reports invalid relationships separately.

It performs offline relationship modeling only. It does not establish network connections or use credentials.

### PrivilegeEscalationAgent

`PrivilegeEscalationAgent` models privilege-transition scenarios from supplied data.

It:

- Accepts a transitions list or tuple.
- Requires each transition to be a mapping.
- Requires non-empty `source_privilege` and `target_privilege` identifiers.
- Produces normalized simulated transitions.
- Reports invalid transitions separately.

It does not exploit vulnerabilities, execute commands, modify permissions, or access remote systems.

## Agent Results

Every agent execution returns an `AgentBehaviorResult` containing:

- `agent_id`
- Final `AgentState`
- Structured output mapping
- Optional metadata mapping

The output mapping is immutable after construction. Agent output should describe what was modeled or processed, not imply that an action was performed against a real system.

Where applicable, agent results include fields such as:

- `execution_mode`
- `simulation_mode`
- `network_activity`
- `verification_status`
- `result_kind`
- Invalid-input counts and details

## Public Agent API

The public agent package exports:

- `BaseAgent`
- `ReconAgent`
- `DiscoveryAgent`
- `ValidationAgent`
- `LateralMovementAgent`
- `PrivilegeEscalationAgent`

Concrete agents are exported through `aapp_mart.agents` and are implemented as distinct subclasses of `BaseAgent`.

## Agent Responsibilities

A MART agent should:

- Represent one clearly defined simulation capability.
- Implement the shared `BaseAgent` interface.
- Validate its required context parameters.
- Produce deterministic, structured output for supported inputs.
- Preserve explicit separation between supplied-data processing and real-world verification.
- Enable or disable independently from other agents.
- Associate modeled behavior with MITRE ATT&CK techniques when supported.

## Execution Model

A scenario may use agents sequentially or in parallel, depending on orchestration configuration.

A typical flow is:

1. Create an `AgentContext` for the scenario.
2. Validate the agent identifier and required parameters.
3. Change the agent state to `RUNNING`.
4. Execute the concrete `_execute(context)` behavior.
5. Change the state to `COMPLETED` or `FAILED`.
6. Return an `AgentBehaviorResult`.
7. Normalize and aggregate outputs through the MART orchestration layer.

Agent state and output should remain consistent with the behavior that actually ran.

## Creating a New Agent

To add a new agent:

1. Create a module under `src/aapp_mart/agents`.
2. Inherit from `BaseAgent`.
3. Define a unique default agent identifier.
4. Implement `_execute(context)` with the required input validation.
5. Return a mapping that follows the standardized result structure.
6. Export the agent through `src/aapp_mart/agents/__init__.py`.
7. Add unit tests covering inheritance, inputs, output, and failure behavior.
8. Document the agent's scope and any MITRE ATT&CK mappings.

New agents should remain modular and should not introduce real-world network or system activity without explicit scope, authorization, and an appropriate safety review.

## Operational Safeguards

Agents should be used only in authorized, controlled simulation environments.

Simulated observations, discovered assets, movement paths, and privilege transitions do not establish that a real system was accessed or that an exploit exists. These results must be distinguished from verified security findings.

The implemented agents may provide structural and scenario-modeling behavior only. Verification and real-world testing require separate tools and authorization.
