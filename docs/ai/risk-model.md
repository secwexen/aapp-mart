# Risk Scoring Model

AAPP-MART uses a deterministic risk scoring model to evaluate identified security risks.

The current scoring implementation follows this formula:

$$
RiskScore = Likelihood \times Impact
$$

The model provides a bounded and reproducible scoring foundation for security risk assessment.

## 1. Likelihood

Likelihood represents the estimated probability of a security risk materializing within the defined assessment context.

The current implementation accepts values within this range:

- Minimum: `0.0`
- Maximum: `1.0`

Likelihood is provided as an assessment input. The current scoring implementation does not independently calculate probability from vulnerability or attack-path data.

Future extensions may consider:

- Vulnerability exploitability
- Exposure level
- Privilege requirements
- Attack-path feasibility

## 2. Impact

Impact represents the potential effect of a security risk.

The current implementation accepts values within this range:

- Minimum: `0.0`
- Maximum: `10.0`

Impact is provided as an assessment input.

Future extensions may consider:

- Asset criticality
- Privilege escalation impact
- Lateral movement amplification
- Business sensitivity

## 3. Risk Score Calculation

The current scoring mechanism multiplies validated likelihood and impact values:

$$
RiskScore = Likelihood \times Impact
$$

The resulting score is bounded by:

$$
0.0 \leq RiskScore \leq 10.0
$$

The maximum score is defined by the shared `MAX_RISK_SCORE` constant.

The calculation is deterministic and does not introduce random factors, external dependencies, or automatic score adjustments.

### 3.1 Validation Rules

The scoring implementation enforces the following rules:

- Likelihood must be a finite numeric value.
- Likelihood must be between `0.0` and `1.0`.
- Impact must be a finite numeric value.
- Impact must be between `0.0` and `10.0`.
- Boolean values are not accepted as numeric inputs.
- Invalid input types and out-of-range values are rejected.
- Scoring factors are immutable after initialization.

## 4. Risk Severity Classification

AAPP-MART maps calculated risk scores to standardized severity levels to provide a consistent interpretation of assessment results.

The severity classification uses the existing shared `Severity` enumeration:

- `INFO`
- `LOW`
- `MEDIUM`
- `HIGH`
- `CRITICAL`

The score-to-severity mapping is deterministic and follows these thresholds:

| Risk Score             | Severity   |
| ---------------------- | ---------- |
| `0.0`                  | `INFO`     |
| `> 0.0` and `< 4.0`    | `LOW`      |
| `>= 4.0` and `< 7.0`   | `MEDIUM`   |
| `>= 7.0` and `< 9.0`   | `HIGH`     |
| `>= 9.0` and `<= 10.0` | `CRITICAL` |

These severity boundaries use the CVSS v3.1 qualitative severity ranges as a reference. The `INFO` level represents AAPP-MART's handling of a zero risk score.

**AAPP-MART RiskScore is not a CVSS score.** It is calculated using AAPP-MART's own likelihood and impact inputs. The severity mapping does not implement CVSS metrics, CVSS calculations, or vulnerability scoring.

Severity is derived from the calculated `RiskScore` through `classify_risk_severity`. It is exposed by `RiskAssessmentResult` as a derived property when a risk score is available. If no risk score is present, severity is `None`.

Invalid, non-finite, unsupported, or out-of-range score values are rejected rather than assigned a severity level.

## 5. Asset Criticality Weighting

Asset criticality weighting is a planned extension.

The proposed model is:

$$
AdjustedRisk = RiskScore \times AssetWeight
$$

Asset weighting is not currently applied by the scoring implementation. A defined weighting scale and validation criteria are required before this capability can be introduced.

## 6. CVSS Integration

CVSS (Common Vulnerability Scoring System) integration is a planned extension.

Potential future capabilities include:

- Using CVSS metrics as additional assessment inputs.
- Supporting vulnerability-related risk modifiers.
- Preserving deterministic scoring behavior.
- Avoiding reliance on CVSS as the sole risk determinant.

CVSS integration is not part of the current scoring implementation. The use of CVSS v3.1 severity boundaries as a reference does not constitute CVSS integration.

## 7. Confidence Score

Confidence scoring is a planned extension intended to represent the reliability and completeness of assessment results.

Potential inputs include:

- Completeness of assessment data.
- Number and significance of assumptions.
- Coverage of the simulated attack path.

Confidence scoring is not currently calculated by the risk scorer.

## 8. Security Boundaries and Operational Safeguards

AAPP-MART is designed as a controlled security validation and simulation engine.

Its operational boundaries include:

- Non-destructive simulation behavior.
- No payload execution.
- No arbitrary command execution on targets.
- No uncontrolled exploitation logic.
- No automated scanning beyond explicitly defined scope.

### 8.1 Scope Restriction

- Targets must be explicitly defined.
- The engine must not autonomously expand assessment scope.

### 8.2 Operational Controls

- Structured logging of simulation activities.
- Deterministic execution boundaries.
- Controlled simulation modes.

These boundaries position AAPP-MART as a defensive security validation and simulation platform.
