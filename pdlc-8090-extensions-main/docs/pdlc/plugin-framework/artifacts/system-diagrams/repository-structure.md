# System Diagram: Repository Structure

## Directory Topology

```mermaid
graph TD
    ROOT[pdlc-agent-plugins/]

    ROOT --> A[.agents/]
    A --> AS[skills/]
    AS --> S1[pdlc-plugin-installer/]
    AS --> S2[pdlc-template-installer/]
    A --> AW[work/ (git-ignored)]

    ROOT --> P[plugins/]
    P --> P1[pdlc-quality-gates/]
    P --> P2[pdlc-agent-guardrails/]
    P --> P3[pdlc-agent-quality/]
    P --> P4[pdlc-data-quality/]
    P --> P5[pdlc-focus-model/]
    P --> P6[pdlc-skill-authoring/]

    ROOT --> L[lib/]
    L --> L1[common.sh]
    L --> L2[plugin_manifest.py]
    L --> L3[plugins_status.py]
    L --> L4[merge_hooks.py]
    L --> L5[hook_helpers.py]
    L --> L6[check_hooks.py]
    L --> L7[check_blocked_sync.py]
    L --> L8[json_io.py]
    L --> L9[merge_pre_commit.py]
    L --> L10[update_check.py]

    ROOT --> R[Root Scripts]
    R --> R1[plugins-install.sh]
    R --> R2[plugins-status.sh]
    R --> R3[plugins-verify.sh]
    R --> R4[plugins-update-check.sh]
    R --> R5[plugin-scaffold.sh]
    R --> R6[pdlc-hook-mode.sh]
    R --> R7[template-install.sh]
    R --> R8[setup.sh]

    ROOT --> D[docs/pdlc/pdlc-agent-plugins/]
    D --> DR[requirements/]
    D --> DF[blueprints/]
    D --> DA[artifacts/]
    D --> DP[plugins/]
```

## Runtime Install Topology

```mermaid
flowchart LR
    SRC[Plugin source in repo]

    SRC -->|Droid| D1[~/.factory/* (symlink)]
    SRC -->|Copilot| C1[.github/copilot/* (symlink)]
    SRC -->|Cursor default| CU1[~/.cursor/* or .cursor/* (file copy)]
    SRC -->|Cursor with --symlink| CU2[~/.cursor/* or .cursor/* (symlink)]

    CU1 --> MF[.plugin-manifest.json tracks copied assets]
```

## Component Mapping at Install Time

```mermaid
flowchart LR
    subgraph Source
        SK[skills/]
        DR[droids/]
        RU[rules/]
        CM[commands/]
        HK[hooks/]
    end

    subgraph Droid
        DSK[skills/]
        DDR[droids/]
        DRU[rules/]
        DCM[commands/]
        DHK[hooks/]
    end

    subgraph Cursor
        CSK[skills/]
        CAG[agents/]
        CRU[rules/]
        CCM[commands/]
        CHK[hooks/]
    end

    subgraph Copilot
        GSK[skills/]
        GAG[agents/]
        GRU[rules/]
        GCM[commands skipped]
        GHK[.github/hooks/]
    end

    SK --> DSK
    SK --> CSK
    SK --> GSK
    DR --> DDR
    DR --> CAG
    DR --> GAG
    RU -->|template-install| DRU
    RU -->|template-install| CRU
    RU -->|template-install| GRU
    CM --> DCM
    CM --> CCM
    HK --> DHK
    HK --> CHK
    HK -->|per-harness hooks| GHK
```
