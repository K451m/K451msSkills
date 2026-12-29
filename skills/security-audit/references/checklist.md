# Security checklist

## Original checklist · 1–125

### 1. Core Security & Infrastructure
1. **API Keys & Secrets** – Verify that all API keys are hidden/securely managed and are not exposed in client-side code.
2. **Git History** – Search the Git history for leaked keys/secrets and flag any compromised keys that need to be rotated.
3. **Environment Variables** – Check all `.env` files and environment variables for proper configuration and missing protections.
4. **Database Security** – Ensure the database is secured and exclusively uses parameterized queries (prepared statements / ORM) to prevent SQL injection.
5. **HTTPS & Security Headers** – Enforce HTTPS and configure standard security headers (e.g., CSP, HSTS, `X-Frame-Options`, `X-Content-Type-Options`).
6. **Passwords & Reset Links** – Ensure passwords are securely hashed (e.g., bcrypt/Argon2) and password reset links have an expiration time.
7. **Authentication & Admin Routes** – Lock down and protect all admin routes with strict authorization.
8. **Session Cookies** – Secure cookies with `HttpOnly`, `Secure`, and `SameSite` attributes.
9. **CSRF & XSS Protection** – Implement protections against Cross-Site Scripting (XSS) and Cross-Site Request Forgery (CSRF).
10. **Server-Side Validation** – Strictly validate all form inputs, prices, and payment logic on the server (never trust the client).
11. **File Uploads** – Restrict allowed file types and file sizes for all uploads, and store them outside executable web roots.
12. **CORS Settings** – Restrict CORS policies as tightly as possible (no unnecessary wildcards).
13. **Rate Limiting** – Implement rate limiting to defend against abuse and brute-force attacks.
14. **Logging** – Log suspicious activities and failed access attempts (without logging secrets or raw passwords).
15. **Debug Mode & Exposed Files** – Disable debug mode for production and check for accidentally publicly accessible files (e.g., backups, configs, logs).
16. **Dependencies** – Update vulnerable packages to secure versions and remove unused packages.
17. **Error Handling & Leakage** – Ensure production responses do not leak stack traces, internal SQL errors, or framework versions.
18. **CI/CD & Supply Chain** – Review build/deployment configs (e.g., GitHub Actions) for overly broad token permissions, unsafe triggers, and unpinned third-party actions.
19. **Backups & Storage Access** – Verify database backups and cloud storage buckets (e.g., S3, GCS, Supabase Storage) are encrypted and not publicly readable.

### 2. Authorization & Business Logic
20. **IDOR / Broken Object Level Authorization (BOLA)** – Verify every endpoint checks that the authenticated user actually owns or has permission to access the requested record ID.
21. **Mass Assignment** – Ensure create/update endpoints explicitly allowlist fields so attackers cannot inject restricted attributes (e.g., `role`, `isAdmin`, `balance`).
22. **Race Conditions / TOCTOU** – Confirm sensitive operations (payments, credits, coupons, inventory) use atomic DB transactions or locking to prevent double-spending.
23. **Webhook Signature Verification** – Ensure incoming webhooks (e.g., Stripe, GitHub) verify cryptographic signatures and timestamps before executing actions.
24. **API Data Exposure (Over-Fetching)** – Check that API responses strip sensitive fields (password hashes, internal IDs, private tokens, unnecessary PII).
25. **Open Redirects** – Validate redirect URLs (e.g., post-login `next=` parameters) against an allowlist or relative-path check.

### 3. Input Handling & Injection Vectors
26. **SSRF (Server-Side Request Forgery)** – Ensure user-provided URLs cannot force the server to request internal/private IPs or cloud metadata endpoints (`169.254.169.254`).
27. **Path Traversal** – Sanitize file names and paths on reads/writes/downloads to prevent `../` directory escape.
28. **Command Injection** – Audit any shell/process execution calls (`exec`, `spawn`, `system`, etc.) to ensure user input is never interpolated directly.
29. **Template Injection** – Check that user input is never concatenated directly into server-side template strings (SSTI) and that auto-escaping is enabled.
30. **XXE File Reads** – Verify XML parsers disable external entities, DTD processing, and external schema loading.
31. **Prototype Pollution** – Audit object merges, deep clones, and query parsers (in JS/TS) to ensure `__proto__`, `constructor`, and `prototype` keys are sanitized or blocked.
32. **ReDoS Server Freeze** – Audit regular expressions (especially on user input) for catastrophic backtracking and verify safe regex engines or input length limits are used.

### 4. Advanced Protocol, Auth & Crypto Vectors
33. **HTTP/2 Rapid Reset** – Check if the server/reverse proxy is patched and enforces stream concurrency/reset rate limits (CVE-2023-44487).
34. **SAML Login Forgery** – Verify XML signatures are strictly validated against a trusted IdP certificate, preventing signature wrapping or unsigned assertions.
35. **GraphQL Aliases** – Check for query depth, complexity, and alias count limits to prevent batching/resource exhaustion attacks.
36. **2FA Code Replay** – Ensure TOTP/OTP codes are invalidated immediately after a single use and cannot be replayed within their time window.
37. **JWT Alg Confusion** – Confirm the server explicitly enforces the expected signing algorithm (e.g., `RS256` vs `HS256`) and rejects the `none` algorithm.
38. **Request Smuggling** – Check proxy/backend alignment on `Content-Length` and `Transfer-Encoding` headers to prevent HTTP desync attacks.
39. **Cache Poisoning** – Ensure unkeyed HTTP headers (like `X-Forwarded-Host`) or query parameters cannot manipulate cached responses served to other users.
40. **Unicode Usernames** – Verify username/identifier normalization (e.g., NFKC) and case-folding to prevent homoglyph/confusable impersonation or bypasses.
41. **Spoofed IP Header** – Confirm rate limiting, logging, and IP-based access controls do not blindly trust `X-Forwarded-For` or `X-Real-IP` without a configured trusted proxy list.
42. **RLS Bypass via View** – Check database views (especially in Postgres/Supabase) to ensure they do not run with definer privileges that bypass Row-Level Security (`security_invoker = true`).
43. **Math.random Tokens** – Verify no session IDs, API keys, password reset tokens, or nonces are generated using `Math.random()` or other non-cryptographic PRNGs.
44. **Timing Attacks** – Ensure comparisons of secrets, hashes, tokens, or signatures use constant-time functions (e.g., `crypto.timingSafeEqual`).
45. **Padding Oracle** – Check that encryption uses authenticated modes (e.g., AES-GCM) rather than unauthenticated CBC padding, and that decryption errors do not leak padding validity.
46. **WebSocket Hijacking** – Confirm WebSocket upgrade requests validate the `Origin` header and enforce proper authentication/CSRF protections.

### 5. Stack-Specific Checks (FastAPI, Next.js, MSSQL, PostgreSQL, Docker & Kubernetes)
47. **FastAPI Exposed Docs & OpenAPI** – Verify `/docs`, `/redoc`, and `/openapi.json` are disabled or restricted behind authentication in production (`docs_url=None`, `redoc_url=None`, `openapi_url=None`).
48. **FastAPI Dependency & Auth Injection** – Confirm protected endpoints consistently enforce auth via `Depends(...)` / global routers and do not accidentally omit auth on helper or internal routes.
49. **FastAPI Pydantic & Serialization** – Ensure `response_model` is strictly defined on endpoints to prevent leaking DB fields, and check that `extra="forbid"` or explicit field allowlists prevent unexpected input.
50. **FastAPI Pickle / Eval / Unsafe Deserialization** – Check for unsafe use of `pickle`, `yaml.load` (use `yaml.safe_load`), `eval`, or `exec` anywhere in the Python backend.
51. **Next.js Client vs. Server Boundary (`NEXT_PUBLIC_`)** – Audit all `NEXT_PUBLIC_*` env vars to ensure no secrets are leaked to the browser bundle, and verify sensitive logic lives strictly in Server Components / Server Actions / API routes.
52. **Next.js Server Actions & Middleware Auth** – Confirm Server Actions and API routes re-verify auth and permissions internally (never relying solely on `middleware.ts`, which can be bypassed in misconfigured paths or version-specific bugs).
53. **Next.js React DangerouslySetInnerHTML & Image/Redirect Config** – Audit any `dangerouslySetInnerHTML` usage, restrict `images.remotePatterns` in `next.config.*`, and check for open redirect risks in `next/navigation` or middleware.
54. **MSSQL Specific Security** – Verify `xp_cmdshell` and unused extended stored procedures are disabled, connection strings enforce encryption (`Encrypt=yes;TrustServerCertificate=no` in prod), dynamic SQL (`EXEC`, `sp_executesql` string concat) is eliminated, and the app does not connect as `sa`.
55. **PostgreSQL Specific Security** – Verify least-privilege DB roles (app does not run as `postgres`/superuser), SSL/TLS connections are enforced (`sslmode=verify-full` or `require`), `pg_hba.conf` restricts access, and dangerous functions/extensions aren't exposed to app roles.
56. **Docker Container Hardening** – Check `Dockerfile`s to ensure containers run as a non-root user, use minimal pinned base images, apply `.dockerignore` (so `.env`/`.git` aren't copied into images), and don't bake secrets into `ENV`/`ARG` build layers.
57. **Docker Compose & Socket Exposure** – Verify `/var/run/docker.sock` is not mounted into untrusted app containers, privileged mode (`privileged: true`) is disabled, and database ports aren't bound to `0.0.0.0` in production.
58. **Kubernetes RBAC & Pod Security** – Audit manifests/Helm charts for least-privilege ServiceAccounts, `automountServiceAccountToken: false` where unneeded, `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, dropped capabilities (`drop: ["ALL"]`), and resource `limits`/`requests`.
59. **Kubernetes Network Policies & Secrets** – Confirm `NetworkPolicy` resources restrict pod-to-pod/egress traffic (e.g., only backend pods can reach MSSQL/PostgreSQL), Ingress enforces TLS, and Kubernetes `Secret`s are encrypted at rest (or managed via an external secrets manager like Vault/External Secrets Operator) rather than committed plaintext in Git.

### 6. Project-Specific Extended Checks (Auto-Discovered)
60. **Additional Components** – Identify any other technologies, services, packages, or integrations used in this project that are not explicitly listed above, add relevant security checkpoints for them, and audit them using the same standard.

### 7. Multi-Tenant SaaS Security
61. **Tenant Data Isolation** – Verify that every database query, API endpoint, background job, file operation, and search function enforces tenant or organization boundaries. A user from Tenant A must never access Tenant B's information.
62. **Cross-Tenant IDOR** – Test whether changing organization IDs, asset IDs, building IDs, apartment IDs, document IDs, or other resource identifiers allows unauthorized cross-tenant access.
63. **Tenant Context Manipulation** – Ensure tenant identifiers supplied through headers, query parameters, request bodies, JWT claims, or cookies cannot override the tenant context established by trusted authentication and authorization logic.
64. **Tenant-Aware Database Queries** – Verify that all database queries involving tenant-owned records include appropriate tenant restrictions, including JOINs, aggregations, exports, reporting, and raw SQL.
65. **Cross-Tenant Cache Leakage** – Ensure Redis, application caches, Next.js caching mechanisms, and CDN caches cannot return another tenant's private information. Review cache keys, cache scope, and invalidation.
66. **Tenant-Aware Background Jobs** – Verify that Celery workers, scheduled tasks, and asynchronous jobs preserve tenant identity and revalidate permissions where necessary.
67. **Tenant File Storage Isolation** – Ensure uploaded documents, images, building plans, and exports are isolated by tenant and protected through authorization checks.
68. **Tenant Enumeration** – Prevent unauthorized users from discovering other organizations, tenant identifiers, customer names, assets, or account existence through APIs, search, errors, or timing differences.
69. **Organization Membership Security** – Verify that users cannot add themselves to organizations, modify memberships, or change organization roles without the required permissions.
70. **Tenant Deletion & Data Lifecycle** – Ensure tenant deletion removes or appropriately retains associated database records, files, caches, scheduled jobs, and backups according to defined retention requirements.

### 8. Authentication, Sessions & Identity Security
71. **Refresh Token Rotation** – Verify that refresh tokens are securely stored, rotated when appropriate, and invalidated after logout, revocation, or detected reuse. Test concurrent refresh requests and token replay.
72. **Session Revocation** – Ensure sessions can be invalidated after password changes, account suspension, administrative revocation, and suspected account compromise.
73. **Session Fixation** – Verify that authentication creates or rotates session identifiers and that attacker-controlled session identifiers cannot survive login or privilege elevation.
74. **JWT Validation Completeness** – Validate JWT signatures, expiration, not-before timestamps, issuer, audience, token type, and key identifiers. Reject malformed tokens and prevent access tokens from being accepted as refresh tokens.
75. **JWT Key Rotation** – Verify that signing keys can be rotated safely, revoked keys cannot authenticate users, and key selection cannot be manipulated through untrusted token headers.
76. **OAuth / OpenID Connect Security** – If OAuth/OIDC is used, verify `state`, `nonce`, PKCE, redirect URI validation, issuer validation, token audience validation, and account-linking protections.
77. **Account Enumeration** – Prevent login, registration, password reset, and account recovery endpoints from revealing whether an email address or account exists through response content or significant timing differences.
78. **Password Reset Token Security** – Ensure reset tokens are cryptographically random, single-use, securely stored, expire appropriately, and are invalidated after successful use.
79. **Email Verification Security** – Ensure email verification tokens are single-use, expire, and cannot be reused to verify another account or bypass identity checks.
80. **Privilege Escalation** – Test whether normal users can become administrators, organization owners, billing administrators, or other privileged roles through API manipulation, mass assignment, or inconsistent permission checks.
81. **Permission Changes & Active Sessions** – Ensure role changes, membership removal, and account suspension take effect across active sessions, cached permissions, WebSockets, and background operations within a defined revocation window.
82. **MFA Recovery & Bypass** – Verify that backup codes, recovery flows, remembered devices, and MFA reset procedures cannot bypass MFA. Store recovery codes securely and enforce single use.
83. **Reauthentication for Sensitive Actions** – Require recent authentication or step-up verification for sensitive operations such as changing passwords, disabling MFA, modifying recovery methods, or transferring organization ownership.

### 9. API Security & Business Logic
84. **API Endpoint Inventory** – Discover all exposed API routes, including undocumented, deprecated, internal, debugging, and versioned endpoints. Verify authentication, authorization, validation, and rate limiting for each applicable route.
85. **Broken Function-Level Authorization** – Verify that users cannot invoke privileged functions by calling administrative API endpoints directly, changing HTTP methods, or bypassing frontend restrictions.
86. **HTTP Method Restrictions** – Ensure endpoints accept only intended HTTP methods and that unexpected methods cannot bypass authorization or mutate state.
87. **Request Body Size Limits** – Enforce maximum request sizes at the reverse proxy and application layers. Include JSON bodies, multipart forms, uploads, and decompressed payloads.
88. **Pagination & Query Limits** – Enforce server-side maximum page sizes, query complexity limits, sorting restrictions, and timeouts to prevent expensive or unbounded database operations.
89. **API Schema Validation** – Validate request bodies, query parameters, path parameters, and headers using strict schemas. Reject unexpected types, invalid enum values, and unsupported fields where appropriate.
90. **API Versioning & Deprecated Routes** – Identify legacy API versions and deprecated endpoints. Ensure old routes do not bypass current authentication, authorization, or validation requirements.
91. **Idempotency for Sensitive Operations** – Use idempotency keys or equivalent mechanisms for payments, billing, invitations, provisioning, and other operations that must not execute multiple times.
92. **Business Workflow Bypass** – Verify that required workflow states cannot be skipped by calling APIs out of order, manipulating status fields, or replaying previous requests.
93. **Batch Endpoint Authorization** – Verify authorization independently for every object in bulk-read, bulk-update, bulk-delete, and export operations. Prevent partial unauthorized access.
94. **Search & Export Data Leakage** – Ensure global search, autocomplete, reporting, CSV exports, and analytics enforce the same tenant and role restrictions as individual record endpoints.
95. **CSV / Spreadsheet Formula Injection** – Sanitize or safely encode exported user-controlled values that spreadsheet applications could interpret as formulas.

### 10. File Uploads, Documents & Content Processing
96. **File Content Verification** – Validate actual file content using signatures and parsers rather than trusting file extensions or client-provided MIME types.
97. **Malware Scanning** – Where appropriate, scan uploaded documents and files using an antivirus engine such as ClamAV or a managed malware-scanning service before making them available to other users.
98. **Archive Extraction Security** – Prevent ZIP Slip, archive traversal, decompression bombs, excessive nested archives, symlink escapes, and uncontrolled extraction resource consumption.
99. **PDF & Document Parser Security** – Audit PDF, Office document, image, and other file parsers for known vulnerabilities, unsafe external references, embedded scripts, and resource-exhaustion risks.
100. **Secure File Downloads** – Verify that download endpoints enforce authorization, use safe `Content-Disposition` handling, and cannot expose arbitrary filesystem paths or private storage objects.
101. **Signed URL Security** – Ensure signed download/upload URLs have limited permissions, appropriate expiration times, object-specific scope, and cannot be reused outside their intended purpose where single-use semantics are required.
102. **Image Processing Security** – Validate image dimensions, decoded pixel counts, file size, metadata handling, and image processing libraries to prevent decompression bombs and parser exploitation.
103. **Temporary File Security** – Ensure temporary files use secure permissions, unpredictable names, controlled locations, and reliable cleanup. Prevent symlink attacks and cross-user access.

### 11. Background Workers, Queues & Scheduled Tasks
104. **Background Job Authorization** – Verify that background tasks cannot be submitted with arbitrary user IDs, tenant IDs, resource IDs, or privileged parameters.
105. **Queue Message Integrity** – Ensure queue messages originate from authorized producers, are validated before processing, and cannot trigger arbitrary commands or unsafe deserialization.
106. **Job Replay & Duplicate Execution** – Ensure sensitive jobs tolerate retries and duplicate delivery without causing duplicate payments, notifications, data changes, or provisioning.
107. **Scheduled Task Permissions** – Verify scheduled tasks use least-privilege credentials and cannot accidentally process records belonging to unauthorized tenants.
108. **Worker Resource Limits** – Apply execution timeouts, concurrency limits, memory restrictions, retry limits, and backoff policies to prevent resource exhaustion.
109. **Dead-Letter Queue Security** – Ensure failed messages and dead-letter queues do not expose secrets or sensitive customer data and cannot be replayed without appropriate authorization.

### 12. Cloud, Infrastructure & Deployment Security
110. **Cloud IAM Least Privilege** – Audit AWS, Azure, GCP, or other cloud IAM permissions. Ensure application identities cannot access unrelated services, secrets, databases, or storage resources.
111. **Cloud Metadata & Workload Identity** – Verify workload credentials use appropriate identity mechanisms and that untrusted application inputs cannot access cloud metadata endpoints or credential services.
112. **Infrastructure-as-Code Security** – Scan Terraform, Helm, Kubernetes manifests, and deployment configuration for insecure defaults, public exposure, excessive privileges, and plaintext secrets.
113. **Production Network Segmentation** – Ensure databases, caches, message brokers, and internal services are not publicly accessible unless explicitly required. Restrict inbound and outbound connections.
114. **Secret Rotation & Lifecycle** – Verify secrets can be rotated without unnecessary downtime, have appropriate access restrictions, and are revoked when compromised or no longer needed.
115. **Deployment Environment Separation** – Ensure development, staging, and production environments use separate credentials, databases, storage, and service identities where appropriate.
116. **Container Image Vulnerabilities** – Scan final container images for known vulnerabilities, outdated system packages, embedded secrets, and unnecessary binaries.
117. **Container Image Provenance** – Verify images originate from trusted registries, use immutable references where practical, and support integrity verification through signed artifacts or equivalent controls.
118. **DNS & Domain Security** – Review DNS records, abandoned subdomains, dangling CNAMEs, and domain ownership risks that could enable subdomain takeover.
119. **TLS Configuration** – Verify supported TLS versions, certificate validity, hostname verification, secure cipher configuration, and certificate renewal mechanisms.
120. **Monitoring & Security Alerts** – Ensure suspicious authentication attempts, privilege changes, unusual exports, secret access, and infrastructure anomalies generate actionable alerts.

### 13. Data Protection, Privacy & Compliance
121. **Sensitive Data Classification** – Identify personal data, financial information, authentication credentials, customer documents, and other sensitive information. Verify appropriate handling and access restrictions.
122. **Encryption at Rest** – Verify sensitive databases, storage volumes, object storage, and backups use appropriate encryption and that encryption keys are securely managed.
123. **Data Retention & Deletion** – Verify that data retention periods are defined and implemented, and that deletion requests are handled consistently across databases, files, caches, logs, and backups.
124. **GDPR / Swiss FADP Security Controls** – Where applicable, assess technical and organizational measures supporting GDPR and the Swiss Federal Act on Data Protection, including access restrictions, data minimization, retention, and breach-response processes. Flag legal or operational requirements requiring human review.
125. **Audit Log Integrity & Access** – Ensure security-relevant audit logs are protected against unauthorized modification or deletion, have controlled retention, and record sufficient information to investigate incidents without unnecessarily exposing personal data.

## Supplemental checklist · 126–200

### 14. Design and failure handling

126. **Trust boundaries** – Trace each priority flow from its caller through services, queues and stores. Record which component authenticates the caller, checks permission and releases data or commits the action.
127. **Business rules** – Write a testable rule for each high-impact action. For example, where dual approval is required, verify the requester cannot approve the same transaction through any supported interface.
128. **Secure startup** – Check that missing or invalid production settings stop startup or disable the affected capability safely. Look for fallback accounts, test providers, default credentials and permissive development settings.
129. **Unavailable security services** – Simulate timeouts and invalid responses from identity or policy services in local tests. Verify that an indeterminate decision cannot grant access or silently extend expired privileges.
130. **Interrupted operations** – Check cancellation, partial commits and failed downstream calls. Verify rollback or reconciliation restores the intended state and releases temporary locks, credits and reservations.
131. **Feature flags and rollout** – Verify who can change security-sensitive flags, how changes are logged and which defaults apply during outages. Check both old and new paths during rollout and rollback.

### 15. Identity lifecycle and delegated access

132. **Service-to-service authorization** – Verify the receiving service authenticates the calling workload and checks its permitted actions. When acting for a user, enforce that user's tenant and permissions as well.
133. **Personal and machine access tokens** – Check owner, scope, expiry, revocation and last-use visibility. Verify offboarding removes access through tokens as well as interactive sessions.
134. **Support impersonation** – Require a scoped grant with an expiry and a recorded reason. Keep the operator and effective user distinct in logs and restrict sensitive actions during impersonation.
135. **Emergency access** – Verify emergency privileges are limited, independently monitored and reviewed after use. Confirm temporary grants actually expire.
136. **Invitations and organization claims** – Bind invitations to the intended recipient, tenant and role. Verify cancellation, single use and expiry. Require proof of control before granting organization membership based on a domain.
137. **Enterprise SSO and provisioning** – Validate tenant-specific identity provider mappings, stable subject identifiers and group-to-role rules. Check that deprovisioning through SCIM or the identity provider prevents unintended account recreation.
138. **Passkeys and WebAuthn** – Use a maintained verifier. Check challenge freshness and single use, expected origin, relying party ID, account binding and the required user verification policy for enrollment and sign-in.
139. **Password acceptance and upgrades** – Check that passwords are never silently truncated, that common or compromised passwords are screened and that password managers work. Verify existing hashes can be upgraded safely after successful authentication.
140. **Session lifetime** – Verify server-enforced idle and absolute timeouts against policy. Confirm background refresh cannot keep a session alive beyond its permitted lifetime.
141. **Recovery contact changes** – Verify the new destination before relying on it, notify the prior contact safely and invalidate obsolete recovery links. Check the support-assisted path as well.
142. **OAuth grants and consent** – Review grant types, granted scopes and revocation. Exclude the resource owner password credentials grant. Confirm disconnecting an integration terminates its ongoing access and scheduled work.

### 16. Browser security and untrusted content

143. **Cookie scope** – Check host and path scope, lifetime and name collisions across applications. Keep session cookies host-only where possible and evaluate the `__Host-` prefix for eligible cookies.
144. **Browser-initiated changes** – Verify every cookie-authenticated state change uses the framework's CSRF defense or an equivalent control. Cover login, logout, multipart forms and alternative request formats. Keep retrieval methods free of business side effects.
145. **Browser rendering** – Trace rich text, Markdown, URLs and server-rendered data into their final browser contexts. Verify context-specific encoding or sanitization and check that the deployed CSP enforces its intended restrictions.
146. **Cross-window messaging** – For `postMessage`, verify the exact target origin for sensitive messages. Validate the sender's origin, expected window and message schema before accepting an action.
147. **Local storage and offline caches** – Inspect browser storage, service workers and cached views for persistent credentials or private responses. Verify logout and account switching prevent the next user from seeing prior data.
148. **Third-party scripts** – Inventory tags and externally hosted scripts on sensitive pages. Review what each can read and transmit. Check change controls, isolation and integrity checks for static assets where supported.
149. **URLs and browser history** – Check whether tokens or personal data persist in URLs, referrers, analytics and redirect chains. Keep necessary one-time links short-lived and remove sensitive parameters from the page after use.
150. **User-controlled active content** – Ensure HTML, SVG and document previews cannot execute with the application's privileges. Verify origin isolation, sandbox permissions and safe response types for content displayed inline.

### 17. APIs, integrations and financial workflows

151. **Non-SQL queries** – Verify NoSQL, directory and search queries use typed parameters or safe builders. Restrict operators, field names and filter expressions to those the caller may use.
152. **Consistent request parsing** – Check that the gateway, framework and validator agree on accepted media types, duplicate parameters and ambiguous fields. Reject requests whose meaning could change between layers.
153. **Trusted link generation** – Verify password resets, invitations and callbacks use a configured public origin or validated tenant domain. Check that forwarded host values come only from trusted infrastructure.
154. **Third-party API responses** – Validate returned schemas, types, size and business meaning before using data. Check deadlines and bounded retries. Provider errors or incomplete responses must never be treated as successful authorization or payment.
155. **Outbound requests** – For URL fetchers and integrations, verify destination policy holds at connection time and after redirects. Restrict schemes, ports and network access. Keep credentials scoped to their intended destination.
156. **Outgoing webhooks** – Check who can register or change destinations, which tenant events they receive and which fields leave the service. Confirm disabled subscriptions stop queued deliveries.
157. **Incoming event processing** – Beyond signature verification, bind each event to the expected provider account, environment and tenant. Use synthetic duplicate and out-of-order events to confirm one business effect and a valid final state.
158. **Payment reconciliation** – Match the trusted provider record to the order, merchant, amount and currency before fulfillment. Verify partial refunds, disputes and cancellations update balances and entitlements consistently.
159. **Abuse of valid workflows** – Check per-account and per-tenant budgets for costly actions such as SMS, exports, paid API calls and provisioning. Verify that distributed workers share limits and that one tenant cannot exhaust shared capacity.
160. **Long-lived channels** – For WebSockets, server-sent events and subscriptions, check authorization for each channel, message and resumed stream. Apply size, connection and slow-consumer limits.
161. **GraphQL authorization** – Check field resolvers, nested objects, node lookups, mutations and subscriptions against the same policy. Ensure batched data loaders cannot reuse private results across authorization contexts.
162. **RPC services** – For gRPC and similar interfaces, verify authentication and authorization across unary and streaming methods. Check message limits, deadlines and which clients can access reflection and diagnostic services.

### 18. Database, file and data lifecycle

163. **Connection pool isolation** – Reuse a test connection across synthetic tenants after success, errors and cancellation. Confirm user context, active roles and tenant settings never carry over to the next request.
164. **Database privilege boundaries** – Review owner, migration and application roles separately. Check default grants, privileged routines, trusted schema resolution and both read and write policies using the actual application role.
165. **Tenant relationships** – Verify that related records belong to compatible tenants. Check parent changes, imports, ownership transfers and soft-delete restoration against database constraints and application rules.
166. **Non-production copies** – Check test fixtures, development dumps, support bundles and preview databases for customer data. Verify masking or synthetic generation happens before data reaches a less trusted environment.
167. **Upload quarantine** – Verify that the exact object version released for viewing passed required checks. Prevent access while scanning is pending or failed, including through thumbnails, previews and direct object links.
168. **Encryption key access** – Verify who can administer keys and who can decrypt application data. Check separation by purpose, key version handling and continued access to authorized historical data during planned rotation.
169. **Telemetry and diagnostic data** – Use synthetic markers to check redaction in traces, error trackers, session replay, crash reports and analytics. Verify filtering occurs before transmission to external processors.
170. **Log authenticity** – Check that untrusted fields cannot forge events or override recorded actor, tenant or outcome. Confirm timestamps and correlation IDs support tracing an action across services without storing credentials.
171. **Privacy requests and processors** – Verify identity and scope for data access, export and deletion requests. Trace completion through search indexes, analytics and external processors. Document retention exceptions for human review.

### 19. Software supply chain and deployment

172. **Source and release permissions** – Check who can merge, override required reviews, publish packages or move release tags. Verify sensitive workflow and infrastructure changes receive the intended independent review.
173. **Package resolution** – Verify private namespaces resolve to approved registries. Check lockfile enforcement, integrity metadata, package installation hooks and the origin of build plugins and downloaded tools.
174. **Build isolation** – Verify untrusted contributions cannot read release secrets, reuse privileged runners or supply caches and artifacts to trusted release jobs without validation. Inspect access left behind after a job finishes.
175. **CI workload identity** – Verify deployment credentials are short-lived where supported. For federated access, restrict the issuer, audience, repository, workflow and permitted branch or environment using provider-supported claims.
176. **Release inventory** – Compare the software bill of materials (SBOM) or equivalent inventory with the shipped artifact. Include transitive dependencies, bundled libraries and operating system packages. Record which release each inventory describes.
177. **Maintenance and advisory coverage** – Identify unsupported runtimes, libraries and base images. Check advisory feed freshness, vendor backports, known exploitation and application reachability before assigning priority.
178. **Artifact verification** – Trace a release from reviewed source to the deployed digest. Confirm the release process rejects unexpected builders, source revisions, artifact mismatches and invalid attestations where provenance is required.
179. **Security check failures** – Review pipeline behavior when a required check fails, times out, skips files or produces no results. Verify exceptions have a narrow scope, owner, rationale and review date.
180. **Infrastructure state files** – Review access, encryption, retention and sharing of deployment plans, state files, outputs and saved CI artifacts. Confirm sensitive values stay protected even when consoles mask them.
181. **Deployment drift** – Compare reviewed settings with rendered manifests and available runtime evidence. Record environment overrides and manual exceptions. Distinguish configuration in source from the deployed state.
182. **Kubernetes enforcement** – Verify the cluster's network plugin enforces the intended policies, selectors match actual workloads and admission controls cover the intended namespaces. Review privileged exceptions.
183. **Alternate entry points** – Check that direct origins, preview deployments, alternate hostnames and management ports receive the intended protections. Restrict operational details exposed by health, metrics and profiling endpoints.
184. **Broker and cache permissions** – Check service-specific access to keys, topics, queues and administrative commands. Verify isolation across tenants and environments, including wildcard subscriptions and shared credentials.

### 20. Detection, recovery and follow-up

185. **Backup independence** – Verify a compromised application or deployment identity cannot delete every recovery copy or its required keys. Review separate permissions, retention locks or offline copies as appropriate.
186. **Restore exercises** – Review a dated restore test or run an authorized exercise with synthetic data in isolation. Confirm integrity, usable keys, tenant permissions, elapsed recovery time and data loss against documented objectives.
187. **Alert delivery** – Trace a synthetic event through collection, detection and a test notification route. Verify who receives it and how a broken logging or alert pipeline is detected. Avoid paging live responders.
188. **Incident readiness** – Check for named responders, escalation paths and rehearsed procedures for leaked credentials, tenant data exposure and compromised releases. Confirm evidence preservation and recovery responsibilities.
189. **Vulnerability follow-up** – Verify there is a private reporting route, a triage owner, a way to identify affected releases and a process for retesting fixes. Review expired exceptions and recurrence of prior findings.

### 21. AI features and automated agents

190. **Instruction boundaries** – Verify that content from users, documents, websites and tools cannot redefine application permissions or override approval requirements. Enforce those decisions in application code outside the model.
191. **Tool permissions** – Check tool and connector scopes, including Model Context Protocol (MCP) servers. Validate arguments and authorize each action as the initiating user. Bind required approvals to the exact action, target and parameters.
192. **Retrieval and memory** – Check document permissions before returning retrieved context or citations. Confirm access changes and deletions propagate to vector indexes, conversation memory and shared caches.
193. **Model output handling** – Treat generated text, links, code and tool arguments as untrusted. Verify context-specific validation before rendering or acting on output. Bound repeated calls, execution time and spending.
194. **Model and data governance** – Verify model and dataset origins, approved providers and data retention settings. Check which content enters prompts, training pipelines and traces, and exclude secrets and unauthorized customer data.

### 22. Other project types

195. **Mobile and desktop storage** – Verify sensitive credentials use platform-protected storage. Review logs, backups, clipboard use, notifications and cached screens for private data that remains after logout or account switching.
196. **Native application entry points** – Check deep links, exported components, interprocess messages and embedded web views. Validate caller identity where available, permitted origins and arguments before privileged actions.
197. **Installers and automatic updates** – Verify update packages and metadata come from trusted publishers. Check integrity, channel separation, rollback policy and recovery from interrupted updates.
198. **Native code and foreign interfaces** – Review size, lifetime and ownership assumptions at native library boundaries. Use existing memory and concurrency diagnostics in isolated test builds where available.
199. **Plugins, extensions and local tools** – Review which directories can supply executable code or configuration, who can write to them and which host privileges extensions inherit. Require explicit trust before running project-supplied automation.
200. **Serverless functions** – Check invocation permissions for each trigger, including direct invocation and event sources. Verify warm instances and temporary storage cannot retain private state across unrelated calls.

## Interpretation notes for the original checks

Use these clarifications when evaluating the original wording. Keep each result under its original ID.

| Check | What to verify |
| --- | --- |
| 1, 3, 51 | Distinguish provider-designated publishable identifiers from secret credentials. Verify their effective permissions and restrictions. Inspect data serialized from server components to the browser as well as public environment variables. |
| 4, 54 | Bind query values even when using an ORM or stored procedure. For identifiers and sort directions that cannot be bound, map allowed choices to fixed application-controlled expressions. |
| 6, 139 | For new password storage, prefer Argon2id where supported and appropriate. For existing bcrypt deployments, assess the work factor, input length handling and upgrade path. An algorithm name alone cannot establish safe storage. |
| 8, 9, 12 | Apply `HttpOnly` to session cookies. A framework may require a distinct CSRF token cookie readable by its client code. Check the actual defense for state changes independently from CORS rules. |
| 36 | For TOTP, check that the verifier accepts a valid code only once in its time window, including across concurrent requests and server instances. The authenticator can continue displaying the code. |
| 40 | Normalization and case folding address identifier equivalence. Visually confusable characters can remain distinct. Review the identifier policy, uniqueness constraints and display safeguards separately. Avoid merging existing accounts automatically. |
| 42, 55 | Evaluate effective database roles, table ownership, `BYPASSRLS`, view behavior and the deployed PostgreSQL version. Test with the application's privileges. A view setting alone cannot establish row isolation. |
| 47 | Confirm the intended audience for API documentation. Record deliberately public documentation and review its contents for unintended disclosure. Verify each protected endpoint independently, even if the schema is hidden. |
| 55, 119 | For PostgreSQL libpq, `sslmode=require` requires encryption but does not check the server hostname. Verify the trust chain and hostname with `verify-full` or the driver's documented equivalent where server identity is required. |
| 59, 182 | Check the network plugin and effective policy in the target cluster. When only manifests are available, record their intended behavior and leave runtime enforcement as **Needs Verification**. |
