# G. Required final report

Write one private `SECURITY_AUDIT_REPORT.md`. If file output is unavailable, return the same report in Markdown and state that no file was written. Preserve the previous audit for comparison. Include the following sections.

1. **Executive summary** – Lead with the highest-impact confirmed issues, the actions needed first and any limits on the assessment. Show how many checks apply and how many remain unverified. For each severity, count the findings initially confirmed, verified as fixed and still open. List informational observations separately.
2. **Scope and technology inventory** – Include the run settings, reviewed revision, environment, components, trust boundaries and coverage gaps. For a repeat audit, identify new, recurring, resolved and still-open findings using evidence for this revision.
3. **Complete checklist results** – Give every ID from 1 through 200 and each project-specific ID one summary row. Group rows by section. Link detailed evidence and findings by ID to avoid repeating text. Use the table below.
4. **Finding details** – Assign a stable finding ID to each distinct root cause. Include related check IDs, affected versions and components, severity and rationale, confidence, prerequisites, expected and observed behavior, impact, redacted evidence, concrete fix and verification result.
5. **Changes implemented** – List modified files, dependency changes, tests added, compatibility implications and rollback steps. In assessment mode, keep proposed changes clearly labeled.
6. **Manual actions** – For each operator task, specify what remains, who should handle it, the target environment and how to verify completion. Cover secret rotation, cloud IAM, proxy, hosting, monitoring and DNS/TLS changes where relevant.
7. **Remaining risks** – Include unresolved findings, unverified controls, missing access, skipped tests and assumptions. Cite any approved exception, its owner and expiry. Keep an accepted vulnerability open until a verified fix exists.
8. **Final verification** – Record sanitized test and scan commands or review methods, versions, pass/fail/skip counts, errors and remaining checks. Identify precisely which changes were tested locally and which were verified in a deployed environment.

### Checklist row format

| ID and title | Status | Severity | Evidence | Finding or safeguard | Change | Verification and result | Manual action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `<ID> <title>` | `<one status>` | `<rating or —>` | `<path:line or evidence ID>` | `<finding ID or control>` | `<change or —>` | `<test ID and outcome>` | `<task ID or —>` |

Cite the revision and file lines for code. For managed controls, cite a dated, redacted configuration record or test result and its environment. Exclude actual credentials and customer data. If evidence is missing, name what is missing. Never invent a location, test result, approval, owner or deadline.

### Status rules

| Status | Minimum evidence |
| --- | --- |
| Vulnerable | A confirmed weakness remains in scope. Record partial fixes and remaining exposure. |
| Needs Verification | Scope, applicability, effectiveness or a required retest is unresolved. State the exact gap. |
| Fixed | A previously confirmed issue was corrected and the relevant verification passed in the stated scope. |
| Protected | Evidence supports the control across the stated scope and all required verification for that scope passed. |
| Not Applicable | Inventory evidence confirms that the feature or condition is absent from the reviewed scope. Give the reason. |

For checks with several components, record their individual results. Summarize an open confirmed issue as **Vulnerable**. Otherwise, any unresolved portion makes the summary **Needs Verification**. Once all applicable portions are verified, use **Fixed** if a finding was corrected, or **Protected** if no correction was needed. Use **Not Applicable** only when the whole check is inapplicable.

Count checks by status and findings by unique finding ID. The five status totals must sum to 200 plus the number of project-specific IDs. Never count one root cause multiple times because it maps to several checks. For a partial run, retain all rows, mark unassessed checks **Needs Verification** and list the next checks to resume.

For example, if one missing authorization rule affects both checks 20 and 62, link both rows to the same finding. If the patch is present but the required tenant tests could not run, keep the finding open and mark the affected rows **Needs Verification** unless the failure is still confirmed.

### Final review before delivery

Confirm the report covers each of these original requirements.

- **Status per item:** Vulnerable / Fixed / Protected / Needs Verification / Not Applicable
- **Location:** Specific file(s) and line number(s) checked
- **Findings:** Brief summary of each vulnerability found or existing safeguard
- **Implemented Fixes:** Concrete code/configuration changes made
- **Additional Checks Added:** Any extra checkpoints created under Section 6 based on what else was found in the project
- **Open Manual To-Dos:** Actions requiring manual intervention (e.g., rotating leaked keys, updating reverse proxy/hosting settings, or adjusting environment variables in production)

Then check whether Git could pick up the report. Run `git check-ignore -q SECURITY_AUDIT_REPORT.md` and `git ls-files SECURITY_AUDIT_REPORT.md` with the report's actual path. If the report is not ignored, or is already tracked, say so in the closing message and warn that `git add .` or the next commit could publish open weaknesses. Offer to add the path to `.gitignore`, or to `.git/info/exclude` to keep the change local. Do not edit either file without the user's agreement, in any mode. An ignore rule has no effect on a tracked file, so in that case also say that it must be removed from the index and that earlier versions stay in the history. Skip this check if the project is not a Git repository.

**Never report the project as fully secure simply because automated tests pass.**
