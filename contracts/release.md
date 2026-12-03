# v1 implementation contract

Use the Python LiteLLM **SDK 1.112.1**, not its administration service. The PyPI release declares MIT; the wheel LICENSE carves out enterprise code. Use only the core SDK `acompletion` and `aembedding` interfaces. Its bundled model catalog lists these initial candidates; account access and live compatibility must be checked before advertising them:

| Public alias | Server-selected route | Allowed operations |
| --- | --- | --- |
| `chat-small` | `openai/gpt-4.1-mini` | chat, streamed chat |
| `chat-sonnet` | `anthropic/claude-sonnet-4-6` | chat, streamed chat |
| `embed-small` | `openai/text-embedding-3-small` | embeddings |

`GET /v1/models` returns only granted aliases in OpenAI list format. `POST /v1/chat/completions` accepts model, messages and optional stream; `POST /v1/embeddings` accepts model and string or list-of-string input. Reject unrecognized request properties. Responses expose the public alias, never a secret reference. SSE uses `data: <JSON>` frames separated by blank lines and a terminal `data: [DONE]` on success. A failure after headers have been sent ends the stream with an error frame, never a synthetic success. Disable ambiguous retries.

| Principal | Authority |
| --- | --- |
| OIDC operator | Manage teams, memberships, provider bindings, aliases, grants and inspect organization usage/audit. |
| OIDC member | Inspect own teams, create and revoke keys in those teams, inspect their usage and use the playground. |
| Project key | List or invoke models granted to its team. No management operations. |

Derive the subject from validated OIDC issuer, audience and token signature. Use issuer-scoped subject identifiers; operators are explicitly configured. Resolve project keys from a digest. Recheck revocation and grants before dispatch. Provider bindings name only operator-approved secret references.

Return OpenAI-style `{"error":{"message":"...","type":"...","code":"..."}}` for inference errors: 400 malformed/unsupported, 401 unauthenticated, 404 unknown or inaccessible alias, 429 rate limited, 502 upstream failure, 503 dependency unavailable, 504 timeout. Include a gateway request ID. Do not include provider errors verbatim. Persist pending before dispatch, record reported tokens or null, distinguish failed, interrupted and unknown, and never record prompt content.

Provisional single-host acceptance targets: sustain 10 non-streamed requests/s for five minutes against a deterministic mock with p95 added gateway latency below 250 ms and no unexpected errors; restore from daily backups within 60 minutes with no more than 24 hours of loss. Test independently of external provider latency. These are targets, not measured results.

### Reproduce the SDK artifact check

Run with Python 3; this inspects the Linux wheel without installing or importing it:

```python
import hashlib
import io
import json
import urllib.request
import zipfile
from email import message_from_bytes

release = json.load(urllib.request.urlopen("https://pypi.org/pypi/litellm/1.112.1/json"))
name = "litellm-1.112.1-cp310-abi3-manylinux_2_28_x86_64.whl"
artifact = next(file for file in release["urls"] if file["filename"] == name)
data = urllib.request.urlopen(artifact["url"]).read()
digest = "83afcd2c18ac5b4c276a8c24c1304bbe285bdccbd89eb983ac11002212917731"
assert hashlib.sha256(data).hexdigest() == artifact["digests"]["sha256"] == digest
with zipfile.ZipFile(io.BytesIO(data)) as wheel:
    metadata = message_from_bytes(wheel.read("litellm-1.112.1.dist-info/METADATA"))
    assert metadata["Version"] == "1.112.1" and metadata["License-Expression"] == "MIT"
    license_text = wheel.read("litellm-1.112.1.dist-info/licenses/LICENSE").decode()
    assert "litellm/enterprise/" in license_text and "MIT" in license_text
    print(license_text.split("Permission is hereby granted")[0])
    catalog = json.loads(wheel.read("litellm/model_prices_and_context_window_backup.json"))
    for model, mode in [("gpt-4.1-mini", "chat"), ("claude-sonnet-4-6", "chat"),
                        ("text-embedding-3-small", "embedding")]:
        assert catalog[model]["mode"] == mode
        print(model, mode)
```
