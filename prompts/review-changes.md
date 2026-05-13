---
name: Review Changes
description: Run a focused multi-agent review of current code changes, then fix in-scope issues.
invokable: true
---

Review the current code changes.

Spawn the following sub-agents with extra-high reasoning. Each sub-agent should review the same changes, but with a different emphasis:

- Correctness
  - Invalid states
  - Race conditions
  - Off-by-one, date, and time bugs
- Security
  - Authorization
  - Object-level access
  - Admin/user role boundaries
  - Multi-tenant leaks
  - Pundit/CanCan gaps
  - Privacy and data exposure
  - Logs leaking PII
  - JSON overexposure
  - View/template leaks
  - Export/download risks
  - Abuse and spam
  - Rate limits
  - Bot resistance
  - Invite/referral abuse
  - Expensive endpoint abuse
- Performance
- Architecture
- Clean code
- Test coverage and quality
  - Brittle tests
  - Over-mocked tests
  - Missing regression tests
  - Meaningful assertions
  - Clean fixtures/factories
  - Controlled time and randomness
- Idiomatic Ruby
- Rails conventions
  - Proper use of scopes, callbacks, and concerns
  - Routing and resource design
  - Service object overuse or underuse
- Accessibility
  - Labels
  - ARIA only where needed
  - Color contrast
  - Screen reader flow
- UX flow
  - Open the browser on affected pages and visually inspect the rendered work
  - Missing empty, loading, or error states
  - Bad form behavior
  - Redirect or flash message weirdness
  - Confirmation text
  - Button labels
  - User-facing consistency
  - Mobile and responsive behavior

Have each sub-agent return findings first, ordered by severity, with file and line references where possible.

Once the review agents return, fix the issues that are clearly in scope for the current changes. Do not expand the scope of the work. If a finding is valid but may be outside the current scope, ask the user whether they want to address it now.

After fixes, run the most relevant tests or checks and summarize:

- issues found
- issues fixed
- issues intentionally deferred or requiring user input
- verification performed
