# 8090 Client Initialization

When skills reference `client`, `writer`, or `search`, wire them from a
`BootResult` after running `boot()`. Use `result.project_id` and
`result.org_id`.

## Plugin Path Resolution

Resolve the plugin location in this order:

1. `FACTORY_PLUGIN_PATH` environment variable, absolute path.
2. `.factory/plugin-path` in the repo root, one-line absolute or relative path.
3. `plugins/8090-extension-ui/` relative to CWD.
4. Sibling directories of CWD: `../<sibling>/plugins/8090-extension-ui/`.

For multi-repo setups:

```bash
export FACTORY_PLUGIN_PATH="/absolute/path/to/plugins/8090-extension-ui"
```

## Initialization Pattern

```python
import os
import sys
from pathlib import Path


def _find_plugin_dir() -> str:
    """Resolve plugin path: env var > .factory/plugin-path > relative > sibling."""
    env = os.environ.get("FACTORY_PLUGIN_PATH")
    if env and Path(env).is_dir():
        return env

    marker = Path(".factory/plugin-path")
    if marker.exists():
        candidate = Path(marker.read_text().strip())
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        if candidate.is_dir():
            return str(candidate)

    rel = Path("plugins/8090-extension-ui")
    if rel.is_dir():
        return str(rel)

    for sibling in Path.cwd().parent.iterdir():
        candidate = sibling / "plugins" / "8090-extension-ui"
        if candidate.is_dir():
            return str(candidate)

    raise FileNotFoundError("Cannot locate 8090 plugin directory")


PLUGIN_DIR = _find_plugin_dir()
sys.path.insert(0, str(Path(PLUGIN_DIR) / "lib"))

from api_client_8090 import SoftwareFactoryClient
from artifact_writer import ArtifactWriter
from boot import boot
from pass_secrets import PassProvider
import search

result = boot("<url_or_uuid>")
project_id = result.project_id
org_id = result.org_id

provider = PassProvider(prefix="pdlc/8090")
token = provider.get("cognito_token")

client = SoftwareFactoryClient(token, project_id, org_id=org_id)
writer = ArtifactWriter(client, validate=True)
results = search.search_blueprints(client, pattern="checkout")
```

`search.search_*()` helpers always take `client` as their first argument. The
pseudocode shorthand in authoring skills may omit this for brevity.

All API methods return `ApiResponse`. Use `resp.json()` for parsed data and
`resp.ok` for success. Do not call `json.loads(resp.body)` directly.
