# PDLC Stage → 8090 Entity Mapping

Fixed convention for how local 7-stage PDLC documents map to 8090 platform entities.

---

## Mapping Table

| Local Stage | 8090 Entity | 8090 Module | Compositing |
|-------------|-------------|-------------|-------------|
| 1 - Requirements | Requirements (Feature) | Refinery | Direct — stage 1 content maps 1:1 |
| 2 - Current State | Requirements (supplement) | Refinery | Composite with stage 1 |
| 3 - Domain Context | Requirements (supplement) | Refinery | Composite with stage 1 |
| 4 - Gap Analysis | Blueprint (Feature) | Foundry | Composite with stage 5 |
| 5 - Solution Design | Blueprint (Feature) | Foundry | Direct — stage 5 content maps 1:1 |
| 6 - Implementation Plan | Work Order (impl plan) | Planner | Mapped to WO implementation_plan field |

---

## Compositing Rules

- **Requirements composite** (stages 1-3): Stage 1 is primary. Stages 2-3
  provide supplementary context pushed as separate sections or appendices
  within the same Refinery requirement document.
- **Blueprint composite** (stages 4-5): Stage 5 is primary. Stage 4 gap
  analysis provides the architectural reasoning behind design decisions.
- **Work order**: Stage 6 maps to the `implementation_plan` structured field,
  not the WO description.
- **Artifacts** (8090 Artifacts module): Used for implementation files (test
  reports, architecture diagrams, exported docs) — NOT for PDLC stage documents.

---

## Feature Creation

When a push introduces components with no upstream feature, the push protocol
creates the feature via REST API before populating its requirement and blueprint.

The `create_feature` endpoint creates both a Refinery requirement document and
a linked Foundry blueprint automatically.

---

## 8090 Entity Types (Complete)

| Entity Type | ArtifactWriter Type | Write Method | Module |
|-------------|-------------------|--------------|--------|
| Requirement | `"requirement"` | `save_requirement()` | Refinery |
| Blueprint | `"blueprint"` | `patch_blueprint()` | Foundry |
| Work Order | `"work_order"` | `update_work_order()` | Planner |
| Feature | `"feature"` | `create_feature()` | Refinery |
| Artifact | `"artifact"` | `upload_artifact()` / `upload_text_artifact()` | Common |
