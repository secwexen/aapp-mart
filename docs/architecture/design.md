# Architecture Design

## 1. Overview

AAPP-MART is a modular cybersecurity platform designed to support AI-powered attack-path prediction, adversarial simulation, and security assessment workflows.

The architecture is organized around three primary components:

- **AAPP (AI-Powered Autonomous Attack Path Prediction):** Responsible for attack-path prediction and structured security analysis.
- **MART (Multi-Agent Red Team Simulation):** Responsible for offline, input-driven adversarial simulation through coordinated agents.
- **ENGINE:** Provides centralized execution orchestration, lifecycle management, and standardized execution results.

The architecture emphasizes modularity, separation of responsibilities, deterministic execution, testability, and extensibility.

## 2. Architectural Principles

AAPP-MART follows these core architectural principles.

### 2.1 Modularity

Each major component has a clearly defined responsibility.

AAPP, MART, and ENGINE are developed as independent modules with explicit integration contracts. Changes within one component should minimize unnecessary impact on other components.

### 2.2 Separation of Responsibilities

The architecture separates prediction, simulation, and orchestration.

- AAPP handles prediction-related operations.
- MART handles simulation-related operations.
- ENGINE coordinates execution and manages shared execution contracts.

This separation improves maintainability and allows individual components to evolve independently.

### 2.3 Deterministic Execution

Where applicable, execution workflows support deterministic behavior through controlled inputs and seed handling.

Deterministic execution improves reproducibility, debugging, and automated testing.

### 2.4 Testability

Core components are designed to support isolated unit testing and integration testing.

Execution contracts, validation mechanisms, and structured results help maintain predictable behavior across component boundaries.

### 2.5 Explicit Failure Handling

Execution failures must be represented consistently.

Components should propagate errors rather than silently producing misleading success results. Failed operations must remain distinguishable from successfully completed operations.

### 2.6 Extensibility

The architecture supports future capabilities through modular interfaces and clearly defined component boundaries.

New predictors, simulation agents, assessment models, and reporting capabilities should integrate without requiring unnecessary changes to unrelated components.

## 3. High-Level Architecture

The platform consists of three primary architectural layers.

### 3.1 AAPP Layer

AAPP provides attack-path prediction and security analysis capabilities.

Its responsibilities include:

- Processing structured prediction inputs.
- Executing prediction workflows.
- Representing prediction results.
- Supporting deterministic and testable prediction behavior.
- Providing prediction-related information to ENGINE.

The architecture establishes a foundation for advanced attack-path prediction capabilities. Deterministic processing and structured execution do not, by themselves, imply that a trained machine learning model is implemented.

### 3.2 MART Layer

MART provides multi-agent simulation capabilities.

Its responsibilities include:

- Managing simulation scenarios.
- Validating simulation structures and actions.
- Coordinating registered agents.
- Executing simulation workflows.
- Managing simulation lifecycle states.
- Producing structured simulation results.
- Handling execution failures consistently.

MART simulations are offline and input-driven. They do not perform real-world exploitation, unauthorized network activity, credential usage, or system modification.

### 3.3 ENGINE Layer

ENGINE acts as the centralized orchestration layer.

Its responsibilities include:

- Managing execution requests.
- Coordinating AAPP and MART workflows.
- Providing shared execution contracts.
- Managing execution lifecycle states.
- Supporting deterministic execution through seed handling.
- Standardizing execution results.
- Propagating execution errors.
- Coordinating lifecycle events.

ENGINE provides a consistent execution interface without taking ownership of the internal prediction or simulation logic.

## 4. Execution Architecture

AAPP-MART uses a centralized execution pipeline to coordinate component operations.

The general execution flow is:

1. An execution request is received.
2. ENGINE processes the request.
3. The appropriate execution workflow is selected.
4. AAPP or MART performs the requested operation.
5. The component returns a structured result.
6. ENGINE manages the final execution state.
7. The execution result is returned to the caller.

The execution pipeline provides a common orchestration mechanism while preserving component-specific responsibilities.

### 4.1 Execution Contracts

Shared execution contracts define how components communicate with ENGINE.

These contracts provide standardized representations for:

- Execution requests.
- Execution responses.
- Prediction results.
- Simulation results.
- Execution states.
- Execution errors.

Explicit contracts reduce coupling between components and improve integration reliability.

### 4.2 Execution Lifecycle

Execution workflows use defined lifecycle states to represent their progress.

The lifecycle management design distinguishes between:

- Pending execution.
- Running execution.
- Successfully completed execution.
- Failed execution.

Components may implement additional internal states where required.

A failed operation must not be represented as successfully completed.

## 5. Simulation Architecture

MART follows a scenario-driven and agent-oriented execution model.

### 5.1 Scenario Management

Simulation scenarios define the sequence of operations to be performed during a simulation.

Scenario management is responsible for:

- Scenario registration.
- Scenario retrieval.
- Duplicate detection.
- Scenario availability.
- Scenario structure validation.

Registered scenarios are managed through the simulation registry.

### 5.2 Scenario Validation

Scenario validation occurs before execution.

The validation process checks structural consistency, scenario identifiers, step identifiers, supported actions, and required agent availability.

All steps must pass pre-execution validation before the simulator begins executing them.

This prevents partially executed simulations caused by invalid scenario definitions.

### 5.3 Agent Coordination

MART coordinates agents through defined execution contracts.

The coordinator manages agent registration, execution ordering, availability, and execution results.

When an agent execution fails or returns an unsuccessful state, the coordinator must prevent subsequent execution steps from continuing when they depend on successful completion.

### 5.4 Simulation Results

Simulation results provide structured information about execution outcomes.

Results must accurately represent the execution state and preserve relevant failure information.

Simulation results are representations of simulated behavior and do not establish real-world exploitability or successful compromise.

## 6. Risk Assessment Architecture

Risk assessment is a planned capability within the AAPP-MART architecture.

The risk assessment foundation is intended to provide structured and testable mechanisms for representing, classifying, and evaluating security risks.

The planned architecture includes:

- Risk assessment data models.
- Risk identification and classification.
- Deterministic risk scoring.
- Risk severity levels.
- Structured assessment results.
- Integration with relevant AAPP workflows.

Risk assessment components should remain modular and independently testable.

Risk assessment capabilities must be introduced incrementally and documented according to their actual implementation status.

The architecture does not assume that advanced risk prediction or machine learning-based risk evaluation is already available.

## 7. Configuration Architecture

Community Edition configuration is managed through a dedicated configuration module.

The configuration architecture provides:

- Centralized settings management.
- Environment-based configuration.
- Configuration validation.
- Explicit configuration error handling.
- Application initialization integration.

Configuration settings are managed independently from Enterprise configuration.

Sensitive configuration values must not be embedded in source code, tests, or committed configuration files.

## 8. API and Application Layer

AAPP-MART provides an application layer for exposing supported functionality.

The FastAPI application is initialized through a centralized application factory.

Application initialization integrates the relevant components, including:

- Configuration settings.
- Execution pipeline.
- AAPP prediction workflow.
- MART simulation workflow.
- Simulation registry.
- Simulator.

The application layer exposes supported execution capabilities without duplicating the internal responsibilities of AAPP, MART, or ENGINE.

## 9. Reporting Architecture

Execution reporting provides structured representations of execution outcomes.

The reporting design supports:

- Execution result representation.
- JSON-based reporting.
- Report retrieval.
- Consistent result serialization.

Reporting components should consume standardized execution results rather than implementing their own prediction or simulation logic.

## 10. Testing and Quality Assurance

Testing is an essential part of the architecture.

The project uses multiple testing levels.

### 10.1 Unit Testing

Unit tests validate individual models, agents, predictors, registries, coordinators, and other isolated components.

### 10.2 Integration Testing

Integration tests validate interactions between AAPP, MART, ENGINE, and the application layer.

### 10.3 Deterministic Testing

Deterministic execution and controlled inputs support reproducible test results.

### 10.4 Failure Testing

Failure scenarios verify that errors are propagated correctly and unsuccessful executions are not reported as successful operations.

### 10.5 Static Analysis

Static analysis tools support code quality and maintainability.

The development workflow includes tools such as:

- Mypy for static type checking.
- Flake8 for style and lint checks.
- Pylint for code quality analysis.
- Pytest for automated testing.
- Coverage.py for test coverage measurement.

## 11. Security Architecture and Boundaries

AAPP-MART Community Edition is designed around authorized, controlled, and offline simulation workflows.

The architecture follows these boundaries:

- Simulation agents operate on provided inputs.
- Simulation execution does not perform real-world exploitation.
- No unauthorized network access is introduced.
- Credentials are not used to compromise external systems.
- Simulation results do not prove actual vulnerabilities or successful compromise.
- Prediction and assessment outputs must not be interpreted as guaranteed real-world attack outcomes.

The platform is intended to complement existing security testing, threat modeling, security validation, and risk assessment processes.

It does not replace authorized penetration testing, vulnerability verification, or human security analysis.

## 12. Community and Enterprise Separation

AAPP-MART maintains a clear architectural separation between Community Edition and future Enterprise functionality.

Community Edition must remain independently usable and must not depend on Enterprise-specific modules, settings, or packages.

Enterprise functionality may extend the architecture through separate components and integration boundaries without introducing dependencies into Community Edition.

## 13. Conclusion

AAPP-MART uses a modular architecture that separates attack-path prediction, multi-agent simulation, and centralized execution orchestration.

AAPP provides prediction-related capabilities, MART manages controlled simulation workflows, and ENGINE coordinates execution through standardized contracts and lifecycle management.

This design establishes a maintainable foundation for the Community Edition while allowing future capabilities to evolve without compromising architectural separation, testability, or security boundaries.
