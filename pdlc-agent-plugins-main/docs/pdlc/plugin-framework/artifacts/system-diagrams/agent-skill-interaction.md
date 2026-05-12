# System Diagram: Agent-Skill Interaction

## Install Flow Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant A as Host Agent
    participant SH as Shell Scripts
    participant FS as Filesystem

    U->>A: "install a plugin"
    A->>A: Infer intent -> plugin + flags
    alt Intent ambiguous
        A->>U: Ask one clarification (harness/scope/path)
        U->>A: Clarified request
    end
    A->>SH: plugins-install.sh <plugin> [flags]
    SH->>FS: Install via symlink or file copy by harness strategy
    FS-->>SH: Operation result
    SH-->>A: Exit code + output
    A->>U: Result + next guidance (reload/restart, conflicts, or retry steps)
```

## Error Recovery Flow

```mermaid
flowchart TD
    A[Script output] --> P1{Contains<br/>"not found"?}
    P1 -- yes --> R1[Show available plugins<br/>Ask to choose again]
    P1 -- no --> P2{Contains "already<br/>installed at user level"?}
    P2 -- yes --> R2[Show uninstall command<br/>Offer to run it]
    P2 -- no --> P3{Contains "is not a symlink"<br/>or copy conflict?}
    P3 -- yes --> R3[Offer --force or --reinstall]
    P3 -- no --> P4{Contains "unmet dependencies"<br/>or "depends on plugins"?}
    P4 -- yes --> R4[Suggest required deps or --all install]
    P4 -- no --> P5{Contains "--copilot requires --project"?}
    P5 -- yes --> R5[Retry with --project .]
    P5 -- no --> P6{Contains "Sibling<br/>project.*not found"?}
    P6 -- yes --> R6[Show available siblings<br/>Ask to choose again]
    P6 -- no --> OK[Success path]
```
