# Apply Protocol

Reads drift reports from prior Inspect, validates freshness, pushes approved changes.

1. **Read drift reports** from `.agents/work/`. None → "Run `inspect drift` first."
2. **Validate changeset freshness**: current `changeset_hash` vs report hash.
   Different → offer re-inspect or proceed with stale analysis.
3. **Validate upstream freshness**: fetch current `version_id`/content hash.
   Different → warn upstream modified since inspection.
4. **Present reports** for per-artifact approval.
5. **Obtain Cognito token**.
6. **Snapshot** approved artifacts before writing.
7. **Apply via ArtifactWriter**:
```python
import sys; sys.path.insert(0, "plugins/8090-extension-ui/lib")
from api_client_8090 import SoftwareFactoryClient
from artifact_writer import ArtifactWriter

client = SoftwareFactoryClient(token, project_id, org_id=org_id)
writer = ArtifactWriter(client)
for artifact in approved_artifacts:
    result = writer.save(artifact.type, artifact.id, artifact.updated_content)
```
8. **Generate push summary**.

Error recovery: see Error Recovery table in SKILL.md.
