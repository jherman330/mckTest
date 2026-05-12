# Rule: Context Management

## MUST
- Context window utilization MUST be monitored per request
- When context exceeds 80% of model limit, older messages MUST be summarized
- Secrets, API keys, and connection strings MUST NOT appear in context
- System prompt token count MUST be tracked and budgeted separately from conversation
- RAG-retrieved content MUST include source attribution metadata

## MUST NOT
- MUST NOT pass full conversation history when a summary would suffice
- MUST NOT embed large documents verbatim — chunk and retrieve relevant portions
- MUST NOT rely on context window for persistent state (use explicit memory store)
- MUST NOT include debug/trace information in production context

## SHOULD
- Token usage SHOULD be tracked per-conversation and per-agent for cost analysis
- Context assembly SHOULD follow priority order: system prompt > tools > working memory > retrieved context > conversation history
- Embedding model SHOULD match between indexing and query time
- Unused context slots SHOULD be reclaimed by reducing retrieval k or conversation window
- Context compression techniques SHOULD be evaluated quarterly
