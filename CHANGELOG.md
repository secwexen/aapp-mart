# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project adheres to [Semantic Versioning](https://semver.org/).

## [v0.0.1] - 2026-09-05

### Added

- Initial project architecture and core module documentation.
- Initial AAPP, MART, and ENGINE architecture descriptions.
- Quickstart guide and usage documentation.
- Ethical-use, development, and testing documentation.
- Initial standalone AAPP-MART demonstration.

## [v0.0.2] - 2026-11-17

### Added

- Added core execution contracts and shared interfaces for AAPP, MART, and ENGINE.
- Added unified execution request and response structures.
- Added prediction and simulation contracts.
- Added centralized execution pipeline and orchestration.
- Added runtime lifecycle management.
- Added deterministic execution support with seed handling.
- Added standardized execution results and error handling.
- Added AAPP-to-ENGINE integration.
- Added MART-to-ENGINE integration.
- Added lifecycle event coordination.
- Added AAPP risk scoring.

### What's Changed

* Bump torch from 2.13.0 to 2.14.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/205
* Update gunicorn requirement from >=26.1.0 to >=26.2.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/204
* Update cryptography requirement from >=50.0.0 to >=50.0.1 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/206
* Update coverage requirement from >=7.16.0 to >=7.16.1 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/208
* Update transformers requirement from >=5.16.1 to >=5.17.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/207
* Update bandit requirement from >=1.7 to >=1.9.4 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/210
* Bump docker/build-push-action from 7.3.0 to 7.4.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/215
* Update types-requests requirement from >=2.32.0 to >=2.33.0.20260906 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/212
* Update twine requirement from >=5.0 to >=7.0.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/214
* Bump docker/setup-buildx-action from 4.3.0 to 4.4.1 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/213
* Update types-pyyaml requirement from >=6.0 to >=6.0.12.20260906 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/209
* Update pip-audit requirement from >=2.7 to >=2.10.1 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/211
* Bump torch from 2.14.0 to 2.14.1 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/217
* Bump docker/login-action from 4.6.0 to 4.7.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/218
* Bump actions/setup-python from 5 to 7 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/223
* Bump actions/checkout from 4 to 7 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/222
* Bump torch from 2.14.1 to 2.15.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/221
* Bump actions/upload-artifact from 4 to 7 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/220
* Bump docker/login-action from 4.7.0 to 4.8.0 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/229
* Bump sigstore/cosign-installer from 4.1.2 to 4.1.3 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/230

**Full Changelog**: https://github.com/secwexen/aapp-mart/compare/v0.0.1...v0.0.2

## [v0.0.3] - 2026-12-07

### Added

- Added local application configuration management.
- Added configuration validation and error handling.
- Added FastAPI application startup integration.
- Added CLI configuration validation.
- Added ENGINE-based AAPP prediction execution.
- Added ENGINE-based MART simulation execution.
- Added end-to-end integration tests for AAPP and MART workflows.
- Added JSON execution reporting and report retrieval.

### Changed

- Integrated AAPP prediction and MART simulation workflows with centralized ENGINE orchestration.
- Standardized execution result handling and API error responses.

### What's Changed

* Bump sigstore/cosign-installer from 4.1.3 to 4.1.4 by @dependabot[bot] in https://github.com/secwexen/aapp-mart/pull/238

**Full Changelog**: https://github.com/secwexen/aapp-mart/compare/v0.0.2...v0.0.3

## [v0.0.4] - 2026-12-14

### Added

- Expanded automated test coverage for MART simulation components.
- Added tests for default offline simulation scenarios.
- Added scenario validation tests covering invalid scenario structures and unsupported actions.
- Added tests for scenario registration, duplicate detection, and lookup behavior.
- Added execution failure and recovery test coverage.

### Changed

- Improved MART simulation execution lifecycle handling.
- Strengthened scenario registration and management.
- Standardized simulation error propagation across MART, Simulation Workflow, and ENGINE.
- Improved validation of simulation scenarios before execution.
- Improved handling of unsuccessful agent execution results.

### Fixed

- Prevented simulation workflows from continuing after unsuccessful agent execution.
- Improved failure-state consistency across simulation components.
- Ensured invalid scenarios are rejected before execution.
- Improved handling of duplicate scenario registrations.

**Full Changelog**: https://github.com/secwexen/aapp-mart/compare/v0.0.3...v0.0.4
