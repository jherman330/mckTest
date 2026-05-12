# Document Templates & Examples

## Overview
Document Templates & Examples provides a standardized template library and companion example documents that guide consistent artifact creation across the Product Development Lifecycle. Teams producing PDLC artifacts — feature requirements, blueprints, work orders, system diagrams, and product overviews — need a reliable structural reference so that every document meets the same quality bar, follows predictable section ordering, and communicates its content without ambiguity. Without templates, authors invent structure ad hoc, reviewers waste time on formatting debates, and downstream consumers (planners, implementers, testers) cannot navigate artifacts reliably.

Examples complement the templates by showing what "good" looks like in practice. A template tells an author which sections to write and what each section should contain; an example shows how real content fills those sections in a concrete domain. Together, they eliminate the cold-start problem for new authors and reduce the review burden for experienced ones.

## Terminology
- **Template**: A canonical document skeleton that defines the mandatory sections, section ordering, and content expectations for a specific PDLC artifact type. Templates include inline guidance and placeholders but contain no domain-specific content.
- **Example**: A fully authored instance of a template set in a concrete domain, demonstrating proper usage of every required section with realistic content.
- **Artifact Type**: A distinct category of PDLC document. Current artifact types include feature requirements, feature blueprint, component blueprint, container blueprint, work order, system diagram, and product overview.
- **Section Guidance**: Inline instructions within a template that describe the purpose, scope, and expected content of a section, helping authors understand what to write without prescribing specific wording.
- **Writing Rules**: Quality constraints embedded in a template that govern style, structural decisions, and content standards for documents of that artifact type.
- **Artifact Category**: A top-level classification grouping related artifact types. Feature-category artifacts describe user-facing capabilities; Foundation-category artifacts describe shared infrastructure and cross-cutting concerns.

## Requirements

### REQ-TMPL-001: Artifact Type Coverage
**User Story:** As a document author, I want a template available for every artifact type in the PDLC, so that I can produce any required document without inventing structure from scratch.

**Acceptance Criteria:**
- **AC-TMPL-001.1:** When a user needs to create a feature requirements document, the system shall provide a template defining the expected structure for that artifact type.
- **AC-TMPL-001.2:** When a user needs to create a feature blueprint, component blueprint, or container blueprint, the system shall provide a dedicated template for each blueprint variant.
- **AC-TMPL-001.3:** When a user needs to create a work order, the system shall provide a template defining the expected structure for work orders.
- **AC-TMPL-001.4:** When a user needs to create a system diagram document, the system shall provide a template defining the expected structure for system diagram artifacts.
- **AC-TMPL-001.5:** When a user needs to create product overview documentation, the system shall provide separate templates for each product overview facet: business problem, current state, personas, product description, success metrics, and technical requirements.

### REQ-TMPL-002: Mandatory Section Structure
**User Story:** As a document author, I want each template to clearly define its mandatory sections and their ordering, so that I produce documents with a consistent structure that reviewers and consumers can navigate predictably.

**Acceptance Criteria:**
- **AC-TMPL-002.1:** Each template shall define an ordered sequence of named sections that constitute a complete document of that artifact type.
- **AC-TMPL-002.2:** Each section within a template shall include inline guidance describing the purpose, scope, and expected content of that section.
- **AC-TMPL-002.3:** When a template section contains repeatable sub-sections (e.g., multiple requirements, multiple components, multiple personas), the template shall demonstrate the repeatable pattern with at least one fully structured instance and placeholder notation indicating repetition.

### REQ-TMPL-003: Writing Conventions and Quality Rules
**User Story:** As a document author, I want templates to include writing conventions and quality rules, so that I produce documents meeting the project's quality bar without needing separate style guides.

**Acceptance Criteria:**
- **AC-TMPL-003.1:** When an artifact type has specific quality constraints (e.g., testability of acceptance criteria, atomicity of requirements, modal verb usage), the template shall state those constraints explicitly within the template.
- **AC-TMPL-003.2:** When an artifact type involves structural decisions with non-obvious trade-offs (e.g., when to split vs. merge sub-features, when to create a component blueprint vs. embed components in a feature blueprint), the template shall provide decision criteria to guide the author.
- **AC-TMPL-003.3:** When an artifact type uses a structured identification scheme (e.g., requirement IDs, acceptance criteria numbering, coverage IDs), the template shall define the naming convention, prefix rules, and numbering format.

### REQ-TMPL-004: Applicability Guidance
**User Story:** As a document author, I want each template to explain when to create that artifact type and when not to, so that I avoid producing unnecessary documents or misusing a template for the wrong purpose.

**Acceptance Criteria:**
- **AC-TMPL-004.1:** When an artifact type has situational usage (not required for every feature or project), the template shall include explicit criteria describing when to create a document of that type.
- **AC-TMPL-004.2:** When an artifact type is commonly confused with another type, the template shall include guidance on when NOT to create that document type and which alternative artifact type to use instead.

### REQ-TMPL-005: Artifact Category Classification
**User Story:** As a document author, I want templates labeled by artifact category, so that I can quickly distinguish feature-level artifacts from foundation-level artifacts and select the right template.

**Acceptance Criteria:**
- **AC-TMPL-005.1:** Each template shall declare its artifact category (e.g., Feature, Foundation) so that authors can identify the template's scope at a glance.
- **AC-TMPL-005.2:** When multiple templates share an artifact category, each template shall clearly state the specific artifact type it covers and how it differs from sibling templates in the same category.

### REQ-TMPL-006: Worked Example Documents
**User Story:** As a document author, I want fully authored example documents demonstrating template usage in a realistic domain, so that I can see what a well-written artifact looks like before writing my own.

**Acceptance Criteria:**
- **AC-TMPL-006.1:** The system shall provide at least one worked example for each of the following artifact types: feature requirements, feature blueprint, component blueprint, and work order.
- **AC-TMPL-006.2:** Each example shall be a complete document that follows its corresponding template structure without omitting any required sections.
- **AC-TMPL-006.3:** Each example shall use a concrete, recognizable domain with realistic content — not abstract placeholders or lorem-ipsum text — so that authors can see how substantive content fills each section.

### REQ-TMPL-007: Example Coherence
**User Story:** As a document author, I want examples set in a shared domain that cross-reference each other, so that I can see how different artifact types relate across the PDLC lifecycle.

**Acceptance Criteria:**
- **AC-TMPL-007.1:** All example documents shall be set within the same domain so that cross-artifact relationships (requirements to blueprints, blueprints to work orders) are visible and traceable.
- **AC-TMPL-007.2:** When an example document references another artifact (e.g., a work order referencing a blueprint, a feature blueprint referencing a component blueprint), the referenced artifact shall also exist as a provided example.
- **AC-TMPL-007.3:** When a work order example includes requirements, those requirements shall be verbatim copies of the corresponding requirements from the feature requirements example, preserving identical IDs, user stories, and acceptance criteria.
