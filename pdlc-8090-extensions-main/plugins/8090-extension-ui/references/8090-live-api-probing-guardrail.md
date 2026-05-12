# Live API Probing Guardrail

8090 is a multi-user SaaS platform. The v2 work-order, blueprint,
requirements, and artifact APIs expose write verbs that mutate production data
with no reliable server-side undo. Schema discovery is allowed only under this
protocol.

## Hard Rules

1. Never include destructive verbs in a multi-probe batch. Read or schema-shape
   probes may be batched; destructive `POST`, `PATCH`, `PUT`, or `DELETE`
   probes must be issued one at a time after explicit user consent.
2. Use bogus identifiers for schema probes wherever the route allows it. Prefer
   `00000000-0000-0000-0000-000000000000` to surface field validation without
   mutating a real entity.
3. Capture state before any verified mutation. Before a destructive call
   against a real entity, GET the current target fields and available activity
   feed, then write `.agents/work/<timestamp>-<entity>-pre-mutation.json`.
4. Sort probes by blast radius: GET schema/state, POST empty patch, POST bogus
   ids, halt and ask the user, then one destructive call after explicit consent.
5. Consent is per-call, not per-session. A prior "yes, run the probes" does not
   cover the destructive call.
6. A 200 response is not a safety signal. The verb name and patch contents
   determine whether the call was destructive.

## Required User Statement

Before a destructive verb against a real entity, produce a short statement with:

- Exact endpoint, such as `POST /v2/project/{pid}/work-orders/update`
- Exact `operation_type`, or HTTP verb if not enveloped
- Target entity id and human-readable label
- Prior value for every field that will change
- Intended new value
- Recovery plan if the call succeeds but the new value is wrong

Then wait for explicit consent. Silence does not count.

## If The Guardrail Fails

If a destructive call is made without this protocol:

1. Stop immediately. Do not chain follow-up calls.
2. Tell the user the endpoint, verb, operation type, entity id/label, new value,
   and whether the prior value is recoverable from the activity feed.
3. Offer recovery options: revert via activity feed, revert to a user-supplied
   value, or leave as-is.
4. Append a lessons-learned entry under `.agents/work/lessons/`.

The plugin helpers, including `SoftwareFactoryClient.update_priority()` and
`SoftwareFactoryClient.update_work_orders()`, are not exempt during probing.
They are exempt only for normal user-initiated workflows where the user's
request is itself the write intent.

## Past Incidents

- 2026-05-08: DELETE on a Foundation blueprint category during schema probing;
  recovered from a pre-incident GET snapshot.
- 2026-05-08: `UpdatePriority` on a real work order during schema discovery;
  recovered prior `no_priority` from the work-order activity feed.
