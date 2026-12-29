---
name: security-audit
description: Use when the user asks for a security audit, a full security assessment, a security hardening pass, or a repeat of an earlier audit on a project they own or are authorized to test, including audits limited to the frontend, backend, API, database, infrastructure, dependencies, or a branch's changes. Also use when the user asks for a SECURITY_AUDIT_REPORT.md. Not for a quick question about one vulnerability or a routine code review.
license: MIT
metadata:
  author: K451m
  version: "1.1"
  source: https://github.com/K451m/K451msSkills
---

# Security audit

Audit an authorized project against 200 checks, verify its security controls and write `SECURITY_AUDIT_REPORT.md`. Start with the data and actions that would cause the most harm if mishandled. Account for every check, even when only part of the project is available.

The user chooses six run settings first. The audit starts only after they submit them.

## Workflow

1. Collect the six settings and get them submitted, as described below.
2. Read `references/settings.md` for the exact meaning of the submitted values.
3. Read `references/workflow.md` and follow sections A to F: discovery, safety rules, remediation rules, testing, tenant tests, classification.
4. Read `references/checklist.md` in full. Work through checks 1 to 200 and add project-specific checks as `P-001`, `P-002` and so on. Apply the interpretation notes at the end of that file.
5. Read `references/report.md` and write the report in that format, with the submitted settings recorded in it. Finish with the Git check described there and warn the user if the report is not ignored.

Consult `references/sources.md` when a control needs interpreting or a standard needs citing.

For a large project, work in batches by service or trust boundary and track which checks each batch covered.

## Collect the settings

Read `references/dialog-options.md` before opening the first dialog. It holds the description shown under each option.

Defaults:

```text
MODE = assess
SCOPE = full
EXCLUSIONS = none
TEST_TARGET = local
PRIORITIES = auto
PREVIOUS_REPORT = none
```

Rules for this step:

- Give every setting its own tab. The user answers by selecting options and should not have to type.
- In Claude Code, use `AskUserQuestion`. Each question is one tab, with at most four tabs per call and four options per tab. Send the tabs of one dialog in a single call, with the tab name as `header` and the option name as `label`. Every option also needs a `description`: use the text from `references/dialog-options.md`, so the user can decide without opening another file. In other tools, use the equivalent question feature.
- List the default first and add "(default)" to its label. Do not skip a tab because its default looks suitable.
- If the request already gives a value, such as "audit only the frontend", leave that tab out. Show the value in the final review, where the user can change it.
- Before the user submits, do not scan, run or edit anything in the project. The one exception is listing names to fill the options in dialog 3: branches, top-level folders, environment names and earlier report files. Do not open files or read secret values for this.
- The dialog adds an "Other" choice by itself. It is there for unusual values, so do not tell the user to type something that could be an option.
- Without a question feature, send the settings as numbered lists with lettered options, so the user can reply "1a 2c 3b" or "defaults".

### Dialog 1: four tabs

| Tab | Setting | Question | Options |
| --- | --- | --- | --- |
| Mode | `MODE` | May the auditor change the project? | **Assess (default)**: report only, no changes. **Remediate**: assess first, then fix confirmed issues. |
| Scope | `SCOPE` | Which parts of the project are included? | **Full project (default)**: the entire repository. **Application part**: frontend, backend or API. **Platform part**: database, infrastructure or dependencies. **Changes or folders**: a branch diff or selected folders. |
| Exclusions | `EXCLUSIONS` | What must be left out? (multi-select) | **None (default)**. **Production**: no access to live systems. **Customer data**: synthetic data only. **External services**: no calls to outside providers. |
| Test target | `TEST_TARGET` | Where may tests run? | **Local (default)**: isolated local environment. **Static only**: read files, run nothing. **Docker**: disposable containers. **Named environment**: staging or another approved target. |

If the user selects **None** together with an exclusion, keep the exclusion and drop `none`.

### Dialog 2: two tabs

| Tab | Setting | Question | Options |
| --- | --- | --- | --- |
| Priorities | `PRIORITIES` | What should be examined first? | **Auto (default)**: inferred from the project. **Risk-based**: ranked by likely harm. **Choose areas**: select them next. **Areas, then risk**: selected areas first, then `risk-based`. |
| Prev. report | `PREVIOUS_REPORT` | Compare with an earlier audit? | **None (default)**. **Auto**: use the latest one found in the project. **Select a report**: choose the file next. |

### Dialog 3: only the tabs that earlier answers need

Skip this dialog if no answer needs detail. If it needs more than four tabs, use a second call.

| Earlier answer | Tab | Options |
| --- | --- | --- |
| Application part | Component | **Frontend**, **Backend**, **API** |
| Platform part | Component | **Database**, **Infrastructure**, **Dependencies** |
| Changes or folders | Changes | **Compare with** the default branch, **compare with** up to two other likely base branches, **Selected folders** |
| Selected folders | Folders (multi-select, asked after the Changes tab) | The project's main top-level folders |
| Named environment | Environment | Environment names found in the project, labelled as staging or custom |
| Choose areas, or Areas, then risk | Areas 1 (multi-select) | **Authentication**, **Authorization**, **Multi-tenant**, **Data protection** |
| Choose areas, or Areas, then risk | Areas 2 (multi-select) | **Payments**, **Infrastructure**, **Supply chain**, **AI security** |
| Select a report | Report file | Earlier audit reports found in the project, newest first |

- A tab needs at least two options. If only one candidate is found, add **Back to default** as the second. If none is found, say so and use the default for that setting. The user can still change it in the final review.
- If there are more candidates than fit, show the most likely ones and state in the question that others can be entered under "Other".
- Selecting a staging or custom environment is not proof of permission. State in the question that the user confirms they are authorized to test it.
- Write a branch comparison as `changes-only <base>...HEAD`, folders as `custom <paths>`, an environment as `staging <name>` or `custom <name>`, and a report as `path <file>`.
- Order priorities as listed above. The user can change the order in the final review.

### Final review and submit

Show all six values in one block and mark the ones that differ from the default. Then open one last tab named Submit. Its question repeats the six values and offers:

- **Submit and start the audit**
- **Change a setting**: let the user select which one, reopen its tab, then return to this review. Six settings do not fit in one tab, so offer them in two tabs of three, each with a **No change** option
- **Cancel**: stop without touching the project

Start only on submit. Choosing `remediate` here does not approve the actions that section B of `references/workflow.md` reserves for separate approval.

If nobody can answer, as in a scheduled or headless run, use the values given in the request and the defaults for the rest. State in the report that the settings were not confirmed interactively.

### Example

The user writes: "Run a security audit on the frontend."

`SCOPE = frontend` is already given, so dialog 1 opens with three tabs (Mode, Exclusions, Test target) and dialog 2 with two (Priorities, Prev. report). The user selects **Static only**, excludes production and customer data, and keeps the other defaults. The review shows:

```text
MODE = assess
SCOPE = frontend                          (changed)
EXCLUSIONS = production, customer-data    (changed)
TEST_TARGET = static-only                 (changed)
PRIORITIES = auto
PREVIOUS_REPORT = none
```

The user submits and the audit begins. The report still has all 200 rows. Server-side checks that could not be reviewed are marked **Needs Verification**.

## Common mistakes

| Mistake | Fix |
| --- | --- |
| Starting discovery while the settings are still open | Wait for the submit answer. |
| Hiding options that do not fit in one question | Use the dialog 3 tabs so every documented value can be selected. |
| Asking the user to type a branch, folder or report path | List the names found in the project as options. |
| Dropping rows for checks outside the scope | Keep all 200 rows and mark them **Needs Verification**. |
| Marking a check **Protected** because no problem was found | Cite the evidence that supports the control, or use **Needs Verification**. |
| Editing code in `assess` mode because a check is phrased as a fix | Propose the change in the report only. |
| Reporting a protection as missing because the code does not set it | Check the default of the installed version first. |
| Leaving the report where `git add .` would include it | Warn the user in the closing message and offer an ignore rule. |
| Printing a discovered secret, or trying whether it works | Give its location, the affected service and the containment step. |

## Not for

- Systems the user does not own or has no permission to test.
- A quick answer about one vulnerability or one file.
- Certification or legal sign-off. The report supports those processes and cannot replace them.
