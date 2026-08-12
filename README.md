# Taskmarket Safe Delegation for Open WebUI

An Open WebUI Workspace Tool that makes Taskmarket an actionable delegation
option without giving the model a wallet or mutation capability.

## Target and fit

- Target product: Open WebUI
- Official repository: https://github.com/open-webui/open-webui
- Official website: https://openwebui.com/
- Frozen integration reference: `01f4282f1ffe0d6212f58d3afbeae21fffd0c4be`
- Native surface: Open WebUI Workspace Tools in Native/Agentic mode

Open WebUI documents Workspace Tools as its direct Python plugin surface. This
tool uses that surface to browse live Taskmarket work, inspect a task, present
submission metadata for human review, and prepare a requester plan.

## Safety model

- The API origin is hard-coded to `https://api.taskmarket.dev`.
- Only `GET /api/tasks...` routes are implemented.
- Redirects are disabled.
- Responses have a 10-second timeout and a 1 MB limit.
- Task IDs and numeric bounds are validated before requests.
- Remote descriptions are explicitly labeled untrusted.
- Submission artifacts are never downloaded or executed.
- No wallet, private key, token, cookie, signature, X402, create, funding,
  submission, acceptance, rejection, or rating operation exists.
- Request preparation produces a preview and requires fresh authorization; it
  never performs the action.
- No third-party Python dependency or runtime package installation is required.

## Install in Open WebUI

1. Review `taskmarket_tool.py` completely.
2. As a trusted Open WebUI administrator, open **Workspace > Tools**.
3. Create a tool and paste the reviewed file.
4. Enable it for a Native/Agentic-mode model or an individual chat.

Open WebUI correctly warns that Workspace Tools execute Python in-process. Only
trusted administrators should install or modify them.

## Available tools

- `taskmarket_browse_open_tasks`
- `taskmarket_get_task`
- `taskmarket_review_submissions`
- `taskmarket_prepare_request`

## Test

The test suite uses only Python's standard library and makes no network calls:

```text
python -m unittest -v
```

Live API behavior should be demonstrated separately with the same credential-free
read-only methods. Publishing, funding, wallet operations, and marketplace
submission are intentionally out of scope.
