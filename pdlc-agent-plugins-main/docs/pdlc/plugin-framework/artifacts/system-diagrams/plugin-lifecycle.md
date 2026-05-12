# System Diagram: Plugin Lifecycle

## Plugin Installation Flow

```mermaid
flowchart TD
    subgraph Input
        U[User / Agent] -->|"install pdlc-quality-gates --cursor"| SKILL
        SKILL[pdlc-plugin-installer skill] -->|delegates| SCRIPT
    end

    subgraph Validation
        SCRIPT[plugins-install.sh] --> V1{Plugin exists?}
        V1 -- no --> ERR1[Error: list available]
        V1 -- yes --> V2{Valid name?}
        V2 -- no --> ERR2[Error: invalid chars]
        V2 -- yes --> V3{OS supported?}
        V3 -- no --> ERR3[Prompt or abort]
        V3 -- yes --> V4{WSL?}
        V4 -- yes --> WARN[Emit WSL warning]
        V4 -- no --> RESOLVE
        WARN --> RESOLVE
    end

    subgraph "Target Resolution"
        RESOLVE[Resolve target dir] --> T1{--copilot?}
        T1 -- yes --> COP[.github/copilot/]
        T1 -- no --> T2{--cursor?}
        T2 -- yes --> CUR[~/.cursor/ or project/.cursor/]
        T2 -- no --> DRD[~/.factory/ or project/.factory/]
    end

    subgraph "Conflict Guard"
        CUR --> GUARD
        DRD --> GUARD
        GUARD[Conflict check] --> G1{User-level<br/>already installed?}
        G1 -- yes --> ERR4[Error: uninstall first]
        G1 -- no --> INSTALL
        COP --> INSTALL
    end

    subgraph "Component Installation"
        INSTALL[Install loop] --> S[skills/ → symlink]
        INSTALL --> C[commands/ → symlink or skip]
        INSTALL --> A[droids/ → agents/ symlink or skip]
        INSTALL --> H[hooks/ → merge + symlink or skip]
        S --> EXCL[Add .git/info/exclude entries]
        C --> EXCL
        A --> EXCL
        H --> EXCL
    end

    EXCL --> SUMMARY[Print summary]
```

## Plugin Status Scan Flow

```mermaid
flowchart LR
    subgraph "Layer Scan"
        L1[User Droid] --> RESOLVE_SYM
        L2[User Cursor] --> RESOLVE_SYM
        L3[Proj Droid] --> RESOLVE_SYM
        L4[Proj Cursor] --> RESOLVE_SYM
        L5[Proj Copilot] --> RESOLVE_SYM
    end

    RESOLVE_SYM[Resolve symlinks] --> MATCH{Starts with<br/>plugins/?}
    MATCH -- yes --> INSTALLED[Installed map]
    MATCH -- no --> SKIP[Ignore]

    subgraph "Discovery"
        AVAILABLE[Scan plugins/*] --> DIFF{In installed?}
        DIFF -- no --> NOT_INST[Not-installed list]
        DIFF -- yes --> ALREADY[Already installed]
    end

    INSTALLED --> OUTPUT
    NOT_INST --> OUTPUT
    OUTPUT[Format output] --> JSON[--json]
    OUTPUT --> TEXT[Human-readable]
```

## Uninstall Flow

```mermaid
flowchart TD
    U[User / Agent] -->|"uninstall pdlc-quality-gates"| SCRIPT
    SCRIPT[plugins-install.sh --uninstall] --> FIND[Find symlinks]
    FIND --> RM_SYM[Remove symlinks]
    RM_SYM --> RM_HOOKS[Unmerge hooks.json entries]
    RM_HOOKS --> RM_EXCL[Remove .git/info/exclude entries]
    RM_EXCL --> CLEAN[rmdir empty dirs]
    CLEAN --> SUMMARY[Print summary]
```
