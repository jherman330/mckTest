# API Staleness Gate

## Overview

The 8090 Software Factory plugin relies on a reverse-engineered API contract — there is no official, versioned API specification. Because the contract is inferred rather than guaranteed, any undetected change to the platform's API can cause silent data corruption when the plugin synchronizes PDLC artifacts. The API Staleness Gate protects against this risk by requiring a freshness check before every plugin session.

The gate compares the 8090 platform's public changelog against a stored record of when the API contract was last verified by a human maintainer. If the platform has published any updates since the last verification, the gate halts all operations and directs the user to seek re-verification. This ensures that no PDLC agent operates against an API whose behavior may have diverged from the contract the plugin was built on.

## Terminology

- **API Contract**: The set of endpoints, request/response shapes, and behaviors the plugin depends on, derived through reverse engineering rather than an official specification.
- **Verification**: A human maintainer's confirmation that the current API contract still accurately reflects the platform's actual behavior.
- **Verification Record**: A persistent, version-controlled record of when the last verification occurred and which platform version was current at that time.
- **Staleness**: The state in which the platform's changelog shows releases newer than the last verification, meaning the API contract may no longer be accurate.
- **Baseline**: The initial verification record created on first run, anchoring all future staleness comparisons to the current point in time.
- **Freshness Check**: The act of comparing the platform changelog against the verification record to determine whether the contract is still current.

## Requirements

### REQ-ASG-001: Mandatory Pre-Operation Gate

**User Story:** As a PDLC agent, I want the plugin to verify that its API contract is still current before I begin any session, so that I never unknowingly operate against a changed API.

**Acceptance Criteria:**

- **AC-ASG-001.1:** When a plugin session begins, the system shall perform the freshness check before any other plugin operation.
- **AC-ASG-001.2:** When the freshness check determines the contract is fresh, the system shall signal that operations may proceed.
- **AC-ASG-001.3:** When the freshness check determines the contract is stale, the system shall halt and prevent all subsequent plugin operations for that session.

### REQ-ASG-002: Changelog-Based Staleness Detection

**User Story:** As a PDLC agent, I want staleness to be determined by comparing platform changelog releases against the last verification date, so that any platform update triggers a review before I continue.

**Acceptance Criteria:**

- **AC-ASG-002.1:** When the platform changelog contains at least one release dated after the verification record's timestamp, the system shall report the contract as stale.
- **AC-ASG-002.2:** When no platform changelog releases are dated after the verification record's timestamp, the system shall report the contract as fresh.
- **AC-ASG-002.3:** When multiple changelog releases exist after the verification timestamp, the system shall report the count of new releases since verification.

### REQ-ASG-002B: Content Hash–Based Staleness Detection

**User Story:** As a PDLC agent, I want the system to detect API contract drift via content hashing, so that any change to the changelog — even one without a parseable date — is caught.

**Acceptance Criteria:**

- **AC-ASG-002B.1:** When the platform changelog is fetched, the system shall compute a SHA-256 hash of the full changelog content.
- **AC-ASG-002B.2:** When the computed hash differs from the hash stored in the verification record, the system shall treat the changelog as changed and report the contract as stale.
- **AC-ASG-002B.3:** When a new baseline is established or reset, the system shall store the current changelog content hash alongside the verification timestamp.

### REQ-ASG-003: Baseline Establishment

**User Story:** As a plugin maintainer, I want the system to automatically establish a baseline on first use, so that there is always a reference point for future staleness comparisons without manual setup.

**Acceptance Criteria:**

- **AC-ASG-003.1:** When no verification record exists, the system shall create one using the current date and time as the verification timestamp.
- **AC-ASG-003.2:** When the system creates a new baseline, it shall report the contract as fresh for that session.
- **AC-ASG-003.3:** When the system creates a new baseline, it shall record the platform version that was current at the time of creation.

### REQ-ASG-004: User Override and Baseline Reset

**User Story:** As a plugin maintainer, I want to be able to reset the verification baseline to the current moment, so that I can accept the risk of proceeding after I have manually confirmed the API contract is still valid.

**Acceptance Criteria:**

- **AC-ASG-004.1:** When the verification record is deleted, the system shall establish a new baseline on the next freshness check.
- **AC-ASG-004.2:** When the system is halted due to staleness, it shall inform the user how to reset the baseline.

### REQ-ASG-005: Staleness Notification

**User Story:** As a PDLC agent, I want clear information about why the gate halted operations and what to do next, so that I can direct the user to the correct remediation steps.

**Acceptance Criteria:**

- **AC-ASG-005.1:** When the contract is stale, the system shall display the date and version at which the contract was last verified.
- **AC-ASG-005.2:** When the contract is stale, the system shall display the date and version of the most recent platform changelog release.
- **AC-ASG-005.3:** When the contract is stale, the system shall advise the user to contact the plugin maintainer for re-verification before continuing.
- **AC-ASG-005.4:** When the contract is stale, the system shall warn that operating against a changed API risks data corruption.

### REQ-ASG-006: Graceful Degradation

**User Story:** As a PDLC agent, I want the gate to allow operations to proceed when it cannot reach the platform changelog, so that temporary network issues do not block my work entirely.

**Acceptance Criteria:**

- **AC-ASG-006.1:** When the platform changelog is unreachable due to a network error, the system shall assume the contract is fresh and allow operations to proceed.
- **AC-ASG-006.2:** When the platform changelog is reachable but contains no parseable release dates, the system shall assume the contract is fresh and allow operations to proceed.
- **AC-ASG-006.3:** When the verification record exists but contains an unparseable timestamp, the system shall report the contract as stale.

### REQ-ASG-007: Version Tracking

**User Story:** As a plugin maintainer, I want the verification record to capture which platform version was current at verification time, so that I can see at a glance how far the platform has progressed since the last check.

**Acceptance Criteria:**

- **AC-ASG-007.1:** When the system establishes or resets a baseline, it shall record the platform version extracted from the changelog alongside the verification timestamp.
- **AC-ASG-007.2:** When reporting staleness, the system shall display both the version at last verification and the current latest version.

### REQ-ASG-008: Verification Record Persistence

**User Story:** As a plugin maintainer, I want the verification record to be version-controlled with the plugin, so that every clone or checkout starts from a known-good verification state rather than creating an unanchored baseline.

**Acceptance Criteria:**

- **AC-ASG-008.1:** The verification record shall be stored in a location that is included in version control.
- **AC-ASG-008.2:** When a user resets the baseline by deleting the verification record, the deletion should not be committed to version control.

## Feature Behavior & Rules

**Gate Positioning:** The freshness check is the very first operation in any plugin session. No API calls, artifact reads, or synchronization operations may occur before the gate produces a "fresh" result.

**Binary Outcome:** The gate produces exactly two outcomes — fresh (proceed) or stale (halt). There is no degraded or partial-operation mode when staleness is detected.

**Fail-Open on Network Errors:** The gate is designed to fail open: if the changelog cannot be retrieved, the system assumes freshness. This trade-off prioritizes availability over safety, on the assumption that network outages are transient and unrelated to API changes.

**Fail-Closed on Corrupt State:** If the verification record exists but is corrupt or contains an invalid timestamp, the gate treats this as a stale condition. This conservative posture prevents a damaged record from silently bypassing the safety check.

**Baseline Is Not Verification:** Establishing a baseline (first run or reset) records "now" as the verification timestamp. It does not constitute an actual verification of the API contract — the maintainer is responsible for ensuring the contract was valid at that point in time.

**Override Scope:** Resetting the baseline affects all future sessions. There is no per-session override; once the baseline is reset, the gate will report fresh until the next platform changelog update.
