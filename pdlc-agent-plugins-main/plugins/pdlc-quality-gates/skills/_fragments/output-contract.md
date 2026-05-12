## Output Contract

Return a structured response with these fields:

- **summary**: 1-3 sentence description of what was done
- **files_modified**: List of file paths with brief change descriptions
- **commit_message**: Suggested commit message (imperative mood)
- **issues**: Problems encountered or concerns
- **open_questions**: Ambiguities needing clarification
- **verification_status**: Commands run and results
- **new_dependencies**: Packages added (empty list if none)
