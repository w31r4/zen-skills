# 数据建模

表与字段的必要性、生命周期、主键和业务 ID、事件与审计、拆表和合表。原专题编号 16–17。

| Layer | Source | Core Insight |
|-------|--------|--------------|
| Provenance | W3C PROV / GitHub Audit / CloudEvents | Keep entity, activity, actor, and occurrence context as independent dimensions |
| Data modeling | Mux / Rails Active Storage / S3 / OneDrive / GitLab DB | Separate durable entities, operations, relationships, projections, and audit; store only facts this system owns |

## Data Model Lens

### Before Splitting Tables: Storage vs. Control Model

- **Storage engine != control model**: A level-triggered controller drives actual state toward the desired `Spec` and reports observations in `Status`. It can skip intermediate events. An edge-triggered workflow tracks explicit transitions. Either model can use SQL or KV/etcd. Never attribute controller responsibilities (validation, scheduling, reconciliation) to the underlying store.
- **Storage history != domain rollback**: low-level MVCC revisions, WAL segments, and append logs get compacted; product-level rollback or reproducibility requires an explicit immutable snapshot entity (e.g., K8s `ReplicaSet`, versioned revision rows, content-addressed digests).
- **Two-stage validation**: reject static schema/policy violations before persistence (DB constraints, API/admission checks); surface external or physical execution failures asynchronously in observed state (`Status` or terminal outcome) rather than holding fragile cross-system transactions.
- **Polymorphic merge vs. typed FK split**: split when concepts own independent lifecycles or require DB-enforced integrity (`artifact` vs. `tag` vs. `blob`); merge into a polymorphic table (`vendor_type + vendor_id + JSON`) only when subsystems share one operational lifecycle and accept losing DB foreign keys.

When the target is a schema, classify each proposed table before discussing columns:

| Role | What the row represents | Typical lifetime |
|------|-------------------------|------------------|
| Durable entity | A business or storage fact that remains after the initiating request ends | Until business deletion or retention expiry |
| Operation/session | Work in progress, such as an upload or import attempt | Until success, failure, cancellation, or timeout |
| Relationship/placement | Why one entity is visible from another context | Until detached or removed from that context |
| Projection/cache | Recomputable data kept for query speed or external synchronization | Until rebuilt, refreshed, or invalidated |
| Audit/event | An immutable occurrence used for traceability, replay, or deduplication | According to an explicit retention policy |

One table should normally own one lifecycle. Mixing roles is allowed only when the simpler design has a named tradeoff, such as Rails Active Storage creating a durable blob before attachment and accepting orphan cleanup.

Investigate these questions yourself using the actual schema, callers, migrations, and cleanup paths. Bring the findings and any remaining tradeoffs to the discussion.

1. **Existence**: What product capability becomes impossible if this table or field is deleted?
2. **Authority**: Which system is the source of truth? Are we storing our own fact, mirroring a provider, or duplicating transport state the provider already owns?
3. **Lifecycle**: What creates, transitions, expires, and finally removes the row? Can its lifecycle be stated without referring to another table's state machine?
4. **Readers**: Which concrete query, authorization decision, recovery path, or user-visible behavior reads this value?
5. **Derivation**: Can the value be derived safely? Persist it only when atomicity, performance, historical truth, or recovery makes derivation insufficient.
6. **Constraint**: Which invariant belongs in a foreign key, unique index, check constraint, or transaction rather than a comment or cleanup job?
7. **Failure residue (Let it crash)**: What remains after a timeout, crash, retry, abandoned form, or partial batch? Can a retry simply re-query missing final results, or is the schema being abused to checkpoint transient in-flight state and progress counters?
8. **Alternative shape**: Compare at least two mature patterns before committing. Table count alone is not a quality metric; clarity of ownership and lifecycle is.

Public evidence has different strengths. An explicit published SQL schema can support field-level comparison. A public API or protocol can support resource and lifecycle boundaries, but must not be presented as proof of a company's internal table design. See [the mature data-model case studies in section 17](#17-mature-data-model-case-studies).

### Public Business IDs vs. Internal Surrogate Keys

When reviewing persisted business tables, separate database-local row identity (`id`) from external domain identity (`<entity>_id`) deliberately rather than by habit:

- Prefer domain-specific public ID names (`file_id`, `experiment_id`, `attempt_id`) over generic `public_id` when identifiers cross API, event, log, or cross-table boundaries.
- Referencing the public business ID across tables enables one-step operational tracing from a URL or log line without translating through internal auto-increment keys, at the deliberate cost of wider string indexes and join keys than `BIGINT`.
- Follow each repository's own `AGENTS.md` or schema specification for concrete column types (e.g., UUID strings vs. `BIGINT`) and legacy compatibility exceptions.

Trace a public ID from a production symptom through the schema. **Can an operator find every relevant relationship in one query?**

---

## 16. Provenance and Audit Modeling — W3C PROV, GitHub Audit Log, CloudEvents

**W3C PROV core distinction:**
- An **entity** is the thing whose provenance matters, such as a file.
- An **activity** is what happened to produce or use it, such as uploading, editing, or migrating.
- An **agent** is the person, organization, or software bearing responsibility for that activity.
- Generation and attribution connect these concepts; they are independent dimensions, not one combined enum.
- Source: [W3C PROV-DM](https://www.w3.org/TR/prov-dm/)

**Audit convention:**
- GitHub audit logs separate the **actor** that performed work from the **action** that occurred.
- CloudEvents defines **source** as the context in which an occurrence happened, not as the responsible actor; `type` describes the occurrence and `subject` identifies the affected thing within that source.
- Sources: [GitHub audit log](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization), [CloudEvents specification](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md)

**Design lens:**
- Keep `who`, `what happened`, `where it happened`, and `what was affected` separate when they can vary independently.
- Avoid composite values such as `user_upload` when future combinations such as user copy, API-triggered agent delivery, or system restore would multiply enum cases.
- Separation does not mean every table stores every dimension. Persist each fact where its lifetime and consumers belong: durable entity attribution on the entity, occurrence/action/context in an append-only audit or event record.

---

## 17. Mature Data-Model Case Studies

These examples are contrasts, not templates. First identify who owns the durable object, who owns transfer state, and what the application must recover after failure.

### Evidence levels

| Evidence | What it can support | What it cannot support |
|----------|---------------------|------------------------|
| Published SQL or migration | Concrete table roles, columns, constraints, and tradeoffs in the published design | A claim that the schema fits a different product unchanged |
| Public API or protocol | Resource boundaries, lifecycle states, identifiers, retry and cleanup obligations | Claims about the provider's private database tables |
| Product observation | User-visible behavior and naming | Hidden storage, transaction, or deletion implementation |

Do not describe an API resource model as a company's internal schema. Mature design review depends as much on evidence quality as on the example itself.

### Mux: operation, durable asset, event inbox, and product metadata

Mux publishes recommended SQL schemas that separate four concerns:

- `mux_uploads` tracks the direct-upload operation, its status, timeout, and eventual asset ID.
- `mux_assets` mirrors the durable video asset and its processing/playback metadata.
- `mux_webhook_events` records incoming events for deduplication, debugging, and reprocessing.
- An optional application `videos` table owns product metadata such as title, user, visibility, and tags.

The important lesson is not "use four tables." Each row has a distinct lifecycle and source of truth. The upload can fail without an asset; the asset can outlive the upload; the webhook event is immutable evidence; product metadata belongs to the application rather than Mux.

Source: [Mux database schema design](https://www.mux.com/docs/integrations/database-schema)

### Rails Active Storage: fewer tables, accepted orphan cleanup

Rails publishes a deliberately compact model:

- `active_storage_blobs` stores uploaded-file metadata.
- `active_storage_attachments` connects application records to blobs.
- `active_storage_variant_records` exists only when generated variants are tracked.

Rails does not require a separate application upload table. With direct uploads, it creates storage/blob state before the business record is attached. The official guide explicitly warns that a file may upload but never attach, and recommends purging unattached blobs.

This is a valid alternative to a first-class upload table when the product does not need durable upload history, resumable coordination, support diagnostics, or retry recovery in its own database. The schema is smaller because it accepts orphan cleanup as the tradeoff; it did not make the incomplete-upload problem disappear.

Source: [Rails Active Storage overview](https://guides.rubyonrails.org/active_storage_overview.html)

### S3 multipart upload: transport state can belong to the provider

Amazon S3 models multipart upload as a separate operation: initiate, upload parts, then complete or abort. S3 issues an upload ID; completion creates the object. Incomplete parts remain billable until completion or abort.

Applications may need to retain the upload ID and completion inputs, but should not automatically reproduce every provider-owned part record in their business database. Persist only the state needed for application recovery, authorization, user-visible progress, or reconciliation.

Source: [Amazon S3 multipart upload overview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)

### OneDrive upload session: temporary resource before final file

Microsoft Graph exposes an upload session with an expiration time and missing byte ranges. The final drive item is a different resource produced when upload completes.

This supports the lifecycle distinction between "an attempt to create a file" and "the file that now exists." It does not reveal OneDrive's internal tables. Use it to reason about boundaries, not to copy columns blindly.

Source: [Microsoft Graph createUploadSession](https://learn.microsoft.com/en-us/graph/api/driveitem-createuploadsession?view=graph-rest-1.0)

### GitLab: table ownership, database boundaries, and enforceable integrity

GitLab's public database dictionary gives every table a description, feature category, schema/database placement, introduction history, size class, and sharding key where applicable. This makes table ownership and operational scale part of the reviewed design rather than tribal knowledge.

Its database guidelines also prefer real foreign keys for associations and database constraints for integrity. For large live tables, GitLab separates adding a constraint from validating existing rows so the desired invariant can be introduced without treating a long lock as an acceptable migration plan.

The lesson is broader than GitLab's exact fields:

- A table should be explainable in one sentence and have an identifiable product owner.
- Logical relationships should normally be enforceable by the database; application-only consistency needs a stated reason.
- Schema correctness and rollout safety are separate design problems. A clean final schema can still require staged migration.
- Scale metadata is not automatically a column on every business row; it belongs in schema documentation and operational tooling unless runtime behavior reads it.

Sources: [GitLab database dictionary](https://docs.gitlab.com/development/database/database_dictionary/), [GitLab foreign keys and associations](https://docs.gitlab.com/development/database/foreign_keys/), [GitLab CHECK constraints](https://docs.gitlab.com/development/database/check_constraints/)

### K3s & Kine: zero business tables, one append-only MVCC log

K3s keeps **zero business SQL tables** in its own repository. It isolates datastore diversity behind a narrow etcd v3 boundary (`pkg/cluster/cluster.go` calling `endpoint.Listen`) and stores K3s-specific state inside existing Kubernetes/KV primitives: cluster bootstrap certificates encrypted under `/bootstrap/<hash>` (`pkg/cluster/storage.go`), node passwords in immutable `v1.Secret` objects (`pkg/nodepassword/nodepassword.go`), disk manifests as `Addon` CRDs (`pkg/deploy/controller.go`), and snapshot metadata as `ETCDSnapshotFile` CRDs (`pkg/etcd/snapshot_controller.go`).

When backed by SQLite, MySQL, or PostgreSQL instead of embedded etcd, Kine implements the entire etcd MVCC/Watch surface on a **single append-only `kine` table** (`id`, `name`, `created`, `deleted`, `create_revision`, `prev_revision`, `lease`, `value`, `old_value` in `pkg/drivers/pgsql/pgsql.go` and `pkg/drivers/sqlite/sqlite.go`):

- **Append-only revisions**: every write or delete inserts a new row; the monotonic `id` acts as `ModRevision`.
- **Lock-free CAS**: `UNIQUE (name, prev_revision)` rejects concurrent stale writes with `ErrKeyExists`.
- **Watch & compaction**: soft-delete tombstones (`deleted = 1` with `old_value`) let `sqllog` poll `WHERE id > ?` sequentially without missing deletes, while a background compactor prunes superseded rows after retaining recent revisions (`pkg/logstructured/sqllog/sql.go`), and a TTL worker handles leased keys (`pkg/ttl/ttl.go`).

**Tradeoff:** K3s gains swappable backends and zero-schema SQLite-to-etcd migration, at the cost of abandoning SQL secondary indexes, joins, foreign keys, and analytical aggregations.

Sources: [K3s `pkg/cluster/storage.go`](https://github.com/k3s-io/k3s), [Kine `pkg/drivers/pgsql/pgsql.go`](https://github.com/k3s-io/kine)

### Harbor: lifecycle-driven splits, polymorphic consolidation, and constraint pushdown

Harbor's PostgreSQL migrations demonstrate both sides of relational schema evolution across releases:

- **Split by independent lifecycle (v2.0, `0030_2.0.0_schema.up.sql`)**: Earlier versions stored `tag` directly on `artifact`, duplicating artifact rows and scan associations whenever multiple tags pointed to one digest. Harbor separated content-addressed physical storage (`blob` with `UNIQUE (digest)`, `project_blob`), immutable logical artifacts (`artifact` with `UNIQUE (repository_id, digest)`), mutable named pointers (`tag` with `UNIQUE (repository_id, name)` and a foreign key to `artifact(id)`), multi-arch DAG edges (`artifact_reference`), and later accessories (`artifact_accessory` in `0080_2.5.0_schema.up.sql`).
- **Consolidate lookalike async job tables (v2.1–2.2, `0040_2.1.0` & `0050_2.2.0`)**: Rather than cloning execution/task tables per subsystem, Harbor collapsed six tables (`replication_execution`, `replication_task`, `replication_schedule_job`, `retention_execution`, `retention_task`, `admin_job`) into polymorphic `execution` + `task` (`vendor_type`, `vendor_id`, `extra_attrs JSON`), and removed redundant parent status counter columns (`total`, `failed`, `succeed`, `in_progress`, `stopped`) in favor of deriving counts from child tasks (`src/pkg/task/dao/model.go`).
- **Push invariants down and avoid DB lookups on hot paths (v2.16, `0190_2.16.0_schema.up.sql`)**: Built-in role permissions remain compile-time in `rolePoliciesMap` so hot-path authorization incurs zero DB reads, while only custom roles persist rules; `UNIQUE (lower(name))` enforces case-insensitive uniqueness in Postgres; and `FOREIGN KEY (role) REFERENCES role (role_id) ON DELETE RESTRICT` closes the count-then-delete race condition.
- **Explicit compromise**: To support safe online GC when concurrent pushes reuse existing digests, Harbor added `status` and optimistic `version` onto `blob` (`0040_2.1.0_schema.up.sql`, `src/pkg/blob/models/blob.go`), trading strict entity-vs-operation purity for GC concurrency safety.

Sources: [Harbor PostgreSQL migrations](https://github.com/goharbor/harbor/tree/main/make/migrations/postgresql)

### Synthesis: what compact schemas have in common

1. **They name ownership clearly.** Provider mirrors, application metadata, transfer operations, and audit evidence do not silently share one row.
2. **They keep only useful state.** A status deserves storage when users, workers, support, retries, or cleanup read it; not merely because the process has stages.
3. **They make residue explicit.** Incomplete uploads, unattached blobs, duplicate callbacks, and abandoned sessions have an owner and cleanup rule.
4. **They distinguish current truth from history.** A current state column answers "what is true now"; an event row answers "what happened." One does not automatically justify the other.
5. **They earn derived columns.** Cached counts, normalized names, and duplicated metadata need a query, invariant, or recovery reason plus a refresh strategy.
6. **They use constraints to compress logic.** Foreign keys, conditional uniqueness, checks, and transactional state changes are often more elegant than extra repair fields and background jobs.
7. **They are small for a reason.** Rails is compact because it accepts orphan cleanup. Mux is explicit because it mirrors an asynchronous provider. S3 and OneDrive can keep transfer detail outside the application database because the provider owns the session.

The review question is therefore not "Can this be done in two tables?" It is: "What facts must this system own, and what is the smallest schema that preserves their independent lifecycles and failure recovery?"
