# Run settings

The user chooses these six values through the questions in `SKILL.md` and submits them before the audit starts. The first block shows the defaults. The tables and examples below explain the options. They do not activate additional settings.

```text
MODE = assess
SCOPE = full
EXCLUSIONS = none
TEST_TARGET = local
PRIORITIES = auto
PREVIOUS_REPORT = none
```

Use the submitted values. Later explicit instructions from the owner take precedence. The defaults above apply to omitted settings. These are instructions for the auditor. No configuration parser is required. Replace sample paths, branch names and environment names with the project's actual values.

### MODE: May the auditor change the project?

Choose one mode. Apply it to every check, including instructions phrased as fixes.

| Example | What the auditor does |
| --- | --- |
| `MODE = assess` | Review the project, run permitted checks and write the report. Propose specific fixes and regression tests. Leave application code, configuration, dependencies and infrastructure unchanged. |
| `MODE = remediate` | Complete the assessment first. Fix confirmed issues in severity order within the authorized scope, add regression tests and verify the changes. Follow section B for actions requiring separate approval. |

An explicit request to fix findings selects `remediate` within the stated scope. If permission to edit is unclear, use `assess`.

### SCOPE: Which parts of the project are included?

Choose one scope. Use `custom` for a combination of components or paths. Unless a revision is specified, review the current authorized revision.

| Example | What to review |
| --- | --- |
| `SCOPE = full` | The entire authorized repository, including application code, configuration, dependencies and deployment files. |
| `SCOPE = frontend` | Browser-facing code, UI components, client-side routing, forms, local storage, sign-in flows and API calls. Document server-side controls that still need independent verification. |
| `SCOPE = backend` | Server-side services, business rules, authentication, authorization, background workers and data access. |
| `SCOPE = api` | API routes, request and response schemas, access policies, rate limits, webhooks and versioned interfaces. |
| `SCOPE = database` | Database roles, grants, schemas, migrations, queries, row-level security and connection settings. |
| `SCOPE = infrastructure` | Container definitions, Kubernetes, cloud permissions, network policies, infrastructure as code and deployment configuration. |
| `SCOPE = dependencies` | Manifests, lockfiles, transitive packages, registries, build dependencies and release provenance. |
| `SCOPE = changes-only main...HEAD` | Changes on the current branch since its common ancestor with `main`, plus context needed to understand their effects. Supply the base branch or revision range. Record the revisions actually compared. |
| `SCOPE = custom apps/web/, packages/ui/` | Only the named paths or services. Separate entries with commas. |

For `changes-only`, record separately whether uncommitted edits were included. If the base revision or a custom path is unavailable, identify the gap and continue with any clearly defined work. Do not silently broaden the scope.

### EXCLUSIONS: What must the auditor leave out?

Use `none` alone or a comma-separated list. Exclusions take precedence over scope. Restrictions from the owner always apply. The list accepts named environments, services, data categories and repository paths.

| Example | What to leave out |
| --- | --- |
| `EXCLUSIONS = none` | No additional exclusions. Existing permissions and safety rules still apply. |
| `EXCLUSIONS = production` | Do not access live production systems. In-scope repository configuration can still be reviewed offline. |
| `EXCLUSIONS = customer-data` | Keep real customer records, files, logs and database copies out of the audit. Use synthetic fixtures. |
| `EXCLUSIONS = external-services` | Do not call external providers. Review integration code locally and use mocks for permitted tests. |
| `EXCLUSIONS = legacy/, sandbox-eu, payroll records` | Omit the named directory, environment and data category. Replace these examples with project-specific exclusions. |

Keep all 200 rows in the report even for a narrow scope. Use **Needs Verification** for checks left unreviewed because of scope, exclusions or missing evidence. Use **Not Applicable** only when the inventory confirms the relevant feature or condition is absent.

### TEST_TARGET: Where may tests run?

Choose one target. Use synthetic data and isolate external effects. Naming an environment does not grant access. If the selected target is unavailable or unauthorized, continue with safe static review and record the tests that remain.

| Example | How to verify |
| --- | --- |
| `TEST_TARGET = static-only` | Inspect source, configuration, manifests and existing evidence without running project code, installation hooks, builds or test suites. Leave unverified runtime behavior open. |
| `TEST_TARGET = local` | Run permitted checks in an isolated local environment with disposable fixtures and mocked integrations. |
| `TEST_TARGET = docker` | Run checks in disposable containers with separate test data, credentials and volumes. Verify the containers cannot reach live services. |
| `TEST_TARGET = staging staging-eu` | Use the explicitly authorized staging environment named `staging-eu`. Confirm the target and test accounts before running checks. |
| `TEST_TARGET = custom qa-sandbox-02` | Use another explicitly approved environment, such as a dedicated QA sandbox. Record its boundaries and permitted tests. |

For `staging` and `custom`, the owner may provide the target name in the request instead of on the settings line. With `MODE = remediate` and `TEST_TARGET = static-only`, label any change that still needs runtime testing **Needs Verification**.

### PRIORITIES: What should the auditor examine first?

Choose `auto` alone or list priorities in order, separated by commas. Priorities change the order of review. They leave the selected scope and reporting requirements intact.

| Example | Start with |
| --- | --- |
| `PRIORITIES = auto` | Infer the starting points from the architecture, sensitive data, privileged actions and business impact. |
| `PRIORITIES = risk-based` | Rank issues across components by likely harm, exposure and prerequisites. |
| `PRIORITIES = authentication` | Sign-in, session lifetime, MFA, recovery and identity providers. |
| `PRIORITIES = authorization` | User roles, object permissions, administrative functions and delegated access. |
| `PRIORITIES = multi-tenant` | Isolation of tenant records, files, caches, jobs and organization memberships. |
| `PRIORITIES = data-protection` | Sensitive data flows, encryption, retention, privacy and redaction. |
| `PRIORITIES = payments` | Order amounts, billing permissions, provider events, refunds and duplicate processing. |
| `PRIORITIES = infrastructure` | Cloud identities, network exposure, container isolation and deployment settings. |
| `PRIORITIES = supply-chain` | Dependency sources, build isolation, CI permissions and release integrity. |
| `PRIORITIES = ai-security` | Model inputs and outputs, agent permissions, connectors, retrieval and memory isolation. |

For example, `PRIORITIES = multi-tenant, authorization, payments` starts with tenant isolation, then checks permissions and payment flows before covering the rest of the selected scope.

### PREVIOUS_REPORT: Which earlier audit should be compared?

Choose one option. Compare findings against current evidence. Preserve the previous report separately before writing the new report.

| Example | How to use the prior report |
| --- | --- |
| `PREVIOUS_REPORT = none` | Run a standalone audit without a historical comparison. |
| `PREVIOUS_REPORT = auto` | Look within the authorized project for the most recent identifiable audit of the same project. Record the chosen file and revision. If the match is unclear, report the gap and continue without a comparison. |
| `PREVIOUS_REPORT = path audits/2026-06/SECURITY_AUDIT_REPORT.md` | Use the specified authorized file. Replace the sample path after `path` with the actual location. If unavailable, record the limitation and continue the current audit. |

### Complete examples

**Frontend-only assessment** with no project execution

```text
MODE = assess
SCOPE = frontend
EXCLUSIONS = production, customer-data, external-services
TEST_TARGET = static-only
PRIORITIES = authentication, data-protection
PREVIOUS_REPORT = none
```

**Full project review with authorized fixes** and isolated container tests

```text
MODE = remediate
SCOPE = full
EXCLUSIONS = production, customer-data
TEST_TARGET = docker
PRIORITIES = multi-tenant, authorization, risk-based
PREVIOUS_REPORT = auto
```

### Before starting

Read all reference files of this skill except `sources.md`, which is for lookup. Record the effective settings in the report. If no project is available, request the repository or relevant files before assessing it. For a large project, work in batches by service or trust boundary. Track the checks and components covered in each batch so the final report can account for the full scope.
