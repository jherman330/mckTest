# Success Metrics

## Key Performance Indicators

| Metric | Target | Measurement Method |
|--------|--------|--------------------|
| Cross-harness install success rate | 100% of supported component types install without error | `plugins-install.sh` exit codes + manual verification |
| Plugin status accuracy | Status report matches actual filesystem state | `plugins-status.sh --json` output vs `ls` of harness directories |
| Time-to-install a plugin | < 5 seconds for local install (symlink-based) | Wall clock time of `plugins-install.sh` |
| Prerequisite + dependency detection | 100% of plugins with README prerequisites or Python deps are surfaced at install time | Plugin-installer skill output verification |
| Artifact context completeness | Agent receives relevant requirements, blueprints, and work orders before implementation | Context review + traceability verification |
| Drift detection coverage | All committed, staged, and unstaged changes analyzed | Three-layer git diff (merge-base, cached, working tree) |

## Leading Indicators

- **Adoption breadth**: Number of distinct harnesses a team actively uses
  plugins through (target: ≥ 2 of 3 supported harnesses).
- **Plugin count**: Number of plugins available in the `plugins/` directory.
- **Install-to-first-use latency**: Time between running the install script
  and an agent successfully loading a skill from the plugin.
- **Dry run adoption**: Percentage of installs preceded by a `--dry-run`
  preview, indicating user confidence in the preview mechanism.
- **Skill-driven install rate**: Percentage of plugin installs performed
  through the `pdlc-plugin-installer` agent skill vs direct shell script invocation.
- **Verification pass rate**: Percentage of sessions where configured checks complete successfully before handoff.

## Lagging Indicators

- **Implementation drift reduction**: Decrease in review feedback attributable
  to missing upstream context (requirements or blueprint claims not reflected
  in code).
- **Agent consistency**: Convergence of agent behavior across harnesses when
  the same plugin set is installed (measured by identical skill availability
  via `plugins-status.sh`).
