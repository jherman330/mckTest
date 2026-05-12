Feature blueprints specify the technical approach, architecture, and
implementation details for a feature. The canonical structure is defined
in the feature-blueprint template.

### Composition First

Before writing feature-specific implementation, identify which Component
Blueprints provide shared capabilities this feature needs. Document each
in the Component Blueprint Composition section. Reference components with
`#ComponentName` mentions and data shapes with `ElementName` mentions. Do
not redefine components from Component Blueprints—describe HOW the feature
USES them (scoping, configuration, data flow).

### Capturing Requirements

For the Feature Summary, reference the corresponding Feature Requirements
Document (FRD) as the authoritative specification. Synthesize the FRD into
a concise summary of what the feature enables and for whom.

### Solution Design

After composition, write the Solution Design section covering
feature-specific implementation not handled by shared capabilities. Use
subsections for Data Model, API Implementation, and UI Implementation as
needed.

Technical specifications typically include:

- Data Model Specifications: Use headers for each schema with names in
  backticks (e.g., "### `User` Table"). Define the schema in code blocks
  with field notation showing types, constraints, and relationships.
  Format each field on its own line. Write a brief paragraph explaining
  the schema's purpose and its relationships with models defined in other
  blueprints.

- API Specifications: Use HTTP method and path as subheadings (e.g.,
  "#### `GET /api/films/search`") with headings grouping related endpoints.
  Describe core functionality and business logic in paragraphs. Include
  request and response data models.

- UI Specifications: Define the core UI components, their behaviors, user
  interactions, and how they relate to system flows. Document all states,
  data contracts, and edge-case behaviors. For each major UI component,
  provide code blocks showing component interfaces, prop types, and state
  types. Include minimal component stubs focused on architecture rather
  than full logic. Use diagrams or state representations when they add
  clarity.

### System Contracts and ADRs

Document Key Contracts (invariants, reliability semantics) and Integration
Contracts (events, APIs, composition expectations) specific to this feature.
Record non-obvious design choices as ADRs with Context, Decision, and
Consequences.
