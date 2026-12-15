# Planning contract v1

| Input | Supported actions | Required subject fields |
|---|---|---|
| issues → issue | opened, edited, reopened | state=open, positive integer number, nonempty title, labels array with name strings |
| pull_request → pull_request | same plus synchronize, ready_for_review | same plus boolean draft |

Send one UTF-8 JSON object up to 1 MiB with action, repository.full_name and one subject. The repository must match the configured owner/name exactly. Body may be null or omitted. Include both additions and deletions as nonnegative integers or omit both to skip size analysis. Extra GitHub metadata is ignored. Duplicate keys, closed subjects, unknown rules and unsupported events fail. Use the examples as fixtures.

The CLI writes one JSON object with version, mode, repository, number, event, action and ordered proposals. Each proposal includes plugin, label, reason and a SHA-256 key over the JSON array of version, repository, number, add_label and case-folded label. Existing labels and duplicates are skipped. The key stays stable across edits. No delivery history is stored. Exit codes are 0 for success, 2 for invalid input or configuration and 3 for denied access.

## Authentication boundary

Use preview for trusted fixtures and GitHub Actions. For webhook processing, supply WEBHOOK_SECRET from the receiver's secret store and WEBHOOK_SIGNATURE from X-Hub-Signature-256. Pipe the unchanged request body to `python3 -m botplugins webhook issues - --repo demo/project`. This checks HMAC-SHA256 before parsing. The caller must enforce request limits, select the event from trusted routing, protect secrets and handle replay. A signature authenticates the body only. The Python plan function performs no authentication. Never load rules from event data.

## Example workflow

After review and merge, a workflow in this repository can use the default branch's action. Pin reviewed commits for production. For another repository, replace the local action with a reviewed immutable reference accessible to that repository. Do not check out untrusted PR code in a privileged context.

```yaml
name: Suggest labels
on:
  issues:
    types: [opened, edited, reopened]
  pull_request:
    types: [opened, edited, reopened, ready_for_review, synchronize]
permissions:
  contents: read
jobs:
  preview:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        with:
          ref: ${{ github.event.repository.default_branch }}
          persist-credentials: false
      - uses: ./
        id: bot
      - env:
          PLAN: ${{ steps.bot.outputs.plan }}
        run: printf '%s\n' "$PLAN"
```

An unavailable event body or incomplete subject fails the step. The action returns a single compact JSON output named plan. Logs include the repository and issue number. Keep logs within the repository's access boundary.
