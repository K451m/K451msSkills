# Dialog options

Show the description under each option. Translate it if the conversation is in another language, but keep the meaning and the setting value. The full rules for each value are in `settings.md`.

## Mode

| Option | Value | Description |
| --- | --- | --- |
| Assess (default) | `assess` | Reviews the project, runs permitted checks and writes the report. Proposes fixes and tests. Your code, configuration, dependencies and infrastructure stay unchanged. |
| Remediate | `remediate` | Completes the assessment first, then fixes confirmed issues in severity order, adds regression tests and verifies the changes. Production-impacting actions still need your approval. |

## Scope

| Option | Value | Description |
| --- | --- | --- |
| Full project (default) | `full` | The entire repository, including application code, configuration, dependencies and deployment files. |
| Application part | see Component | Only the frontend, the backend or the API. You select which one next. |
| Platform part | see Component | Only the database, the infrastructure or the dependencies. You select which one next. |
| Changes or folders | see Changes | Only what changed on the current branch, or only selected folders. You select which next. |

## Exclusions

| Option | Value | Description |
| --- | --- | --- |
| None (default) | `none` | No additional exclusions. Existing permissions and safety rules still apply. |
| Production | `production` | No access to live production systems. Configuration files in the repository can still be reviewed offline. |
| Customer data | `customer-data` | Keeps real customer records, files, logs and database copies out of the audit. Uses synthetic data. |
| External services | `external-services` | No calls to external providers. Integration code is reviewed locally and tests use mocks. |

## Test target

| Option | Value | Description |
| --- | --- | --- |
| Local (default) | `local` | Runs permitted checks in an isolated local environment with disposable test data and mocked integrations. |
| Static only | `static-only` | Reads source, configuration and existing evidence. Runs no project code, builds or tests, so runtime behavior stays unverified. |
| Docker | `docker` | Runs checks in disposable containers with separate test data, credentials and volumes, and no access to live services. |
| Named environment | see Environment | Uses staging or another environment you are authorized to test. You select it next. |

## Priorities

Priorities change the order of the review. The scope stays the same.

| Option | Value | Description |
| --- | --- | --- |
| Auto (default) | `auto` | Starting points are inferred from the architecture, sensitive data, privileged actions and business impact. |
| Risk-based | `risk-based` | Ranks issues across all components by likely harm, exposure and prerequisites. |
| Choose areas | the selected areas | You select the areas to examine first, such as authentication or payments. The rest of the scope follows. |
| Areas, then risk | the selected areas, then `risk-based` | Starts with the areas you select. Everything after them is ranked by risk. |

## Prev. report

| Option | Value | Description |
| --- | --- | --- |
| None (default) | `none` | Runs a standalone audit without a historical comparison. |
| Auto | `auto` | Looks in the project for the most recent audit of the same project and compares against it. Continues without a comparison if the match is unclear. |
| Select a report | `path <file>` | Compares against one specific earlier report. You select the file next. |

## Component

| Option | Value | Description |
| --- | --- | --- |
| Frontend | `frontend` | Browser-facing code, UI components, client-side routing, forms, local storage, sign-in flows and API calls. |
| Backend | `backend` | Server-side services, business rules, authentication, authorization, background workers and data access. |
| API | `api` | API routes, request and response schemas, access policies, rate limits, webhooks and versioned interfaces. |
| Database | `database` | Database roles, grants, schemas, migrations, queries, row-level security and connection settings. |
| Infrastructure | `infrastructure` | Containers, Kubernetes, cloud permissions, network policies, infrastructure as code and deployment configuration. |
| Dependencies | `dependencies` | Manifests, lockfiles, transitive packages, registries, build dependencies and release provenance. |

## Changes

| Option | Value | Description |
| --- | --- | --- |
| Compare with `<base>` | `changes-only <base>...HEAD` | Changes on the current branch since it split from `<base>`, plus the context needed to understand their effects. |
| Selected folders | `custom <paths>` | Only the folders you select next. |

## Areas 1 and Areas 2

| Option | Value | Description |
| --- | --- | --- |
| Authentication | `authentication` | Sign-in, session lifetime, MFA, recovery and identity providers. |
| Authorization | `authorization` | User roles, object permissions, administrative functions and delegated access. |
| Multi-tenant | `multi-tenant` | Isolation of tenant records, files, caches, jobs and organization memberships. |
| Data protection | `data-protection` | Sensitive data flows, encryption, retention, privacy and redaction. |
| Payments | `payments` | Order amounts, billing permissions, provider events, refunds and duplicate processing. |
| Infrastructure | `infrastructure` | Cloud identities, network exposure, container isolation and deployment settings. |
| Supply chain | `supply-chain` | Dependency sources, build isolation, CI permissions and release integrity. |
| AI security | `ai-security` | Model inputs and outputs, agent permissions, connectors, retrieval and memory isolation. |

## Folders, Environment and Report file

These options come from the project, so write a short description for each one:

- Folder: its path and, where the name makes it clear, what it contains. Do not guess.
- Environment: whether it will be recorded as `staging` or `custom`, and that selecting it confirms the user is authorized to test it.
- Report file: its path and last modified date.
- Back to default: the default value and what it does.

## Submit

| Option | Description |
| --- | --- |
| Submit and start the audit | Starts now with the six values shown. |
| Change a setting | Reopens the tab of one setting, then returns to this review. |
| Cancel | Stops here. Nothing in the project has been changed. |
