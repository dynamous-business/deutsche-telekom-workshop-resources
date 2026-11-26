# Sample spec: usage alerts (for Exercise 1)

A deliberately imperfect spec. Run `spec-stress-test` on it if you don't have a spec of your own, then sort every
gap it finds into a **choice** (the agent can decide it, and should write the decision down) or a **fact** (only an
experiment against the real system can settle it).

---

## PRD

**Problem.** Team leads find out their team has gone over its monthly usage quota only when the invoice arrives.
Teams regularly go over without noticing.

**Goal.** Warn a team lead before the quota runs out, early enough to act.

**Out of scope.** Changing quotas. Billing. Alerts for individual users.

## Spec

### What it does
A scheduled job checks each team's usage and sends the team lead an alert when usage passes 80% of the quota.

### Where the data comes from
- Usage comes from the metering service: `GET /teams/{id}/usage`. It returns the team's current usage.
- Quotas live in the `teams` table, column `quota`.
- The quota resets with the team's billing cycle.

### When to alert
- Send an alert when usage is above 80% of the quota.
- Send another alert at 100%.
- Don't send the same alert twice.

### How to alert
- Email the team lead. The email says how much of the quota is used and when it resets.
- If the email fails, try again.

### Schedule
- The job runs every hour.

### Done when
- A team at 85% gets one alert.
- A team at 50% gets nothing.
- The alert shows the right reset date.
