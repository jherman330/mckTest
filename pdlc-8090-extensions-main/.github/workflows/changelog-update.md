---
description: >
  When a new release is published, assign Copilot coding agent to create
  a pull request that updates CHANGELOG.md with the release notes.
on:
  release:
    types: [published]
permissions:
  contents: read
tools:
  github:
    toolsets: [repos]
safe-outputs:
  assign-to-agent:
    name: copilot
    target: "*"
    github-token: ${{ secrets.GH_AW_AGENT_TOKEN }}
---

# Update CHANGELOG

A new release **${{ github.event.release.tag_name }}** was just published.

## Your task

1. Read the current `CHANGELOG.md` in the repository root. If it does not
   exist, create it with a top-level heading `# Changelog` and a brief intro
   line: `All notable changes to this project are documented in this file.`

2. Add a new section **at the top** of the changelog (immediately after the
   heading and intro) for version `${{ github.event.release.tag_name }}`
   with today's date in `YYYY-MM-DD` format.

3. Populate the section with the release notes from the GitHub release body.
   Organise entries under conventional-commit categories when possible:
   - **Breaking Changes**
   - **Features**
   - **Bug Fixes**
   - **Other**
   Omit any category that has no entries.

4. Preserve all existing changelog entries below the new section.

5. Open a pull request titled
   `chore: update CHANGELOG for ${{ github.event.release.tag_name }}`
   targeting `main`.
