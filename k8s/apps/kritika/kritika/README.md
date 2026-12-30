# Kritika

The dashboard at <https://kritika.cbannister.xyz> uses Pocket ID with the
`admin` group. The public hostname only accepts GitHub's signed
`POST /hooks/github` deliveries. The private GitHub App is
[Kritika for Zariel](https://github.com/apps/kritika-for-zariel).
Install it on selected repositories and enable each repository in Kritika.
Reviews send pull request and repository context to Anthropic. Kritika also
sends code chunks from enabled repositories to OpenAI for similar-code indexing.

Anthropic usage draws on the monthly API credits of the linked Claude plan,
which do not roll over. When they run out, reviews fail until the next credits
arrive. Each review comment ends with what the pull request's reviews cost.

Review and indexing Jobs run under the `gvisor` RuntimeClass provided by
Katl. The chart's admission policy requires that class for runner Jobs.
The server uses the default runtime.

Automatic PR reviews are enabled for repositories enabled in Kritika.
Confidence scores are advisory unless a repository's `.kritika.yaml` sets
`confidence.gate`. This repository does: a P0 or P1 finding, an unanswered
concern or a failed review fails the `Kritika / Review` status, which stops
Renovate from automerging. A person can still merge. Its reviews start when
the Flate workflow adds the `flate/rendered` label, or on request.

External Secrets reads `ANTHROPIC_API_KEY` and `OPENAI_API_KEY` from `kritika` and the GitHub App
credentials from `kritika-github` in the `k8s` 1Password vault. Rotate the
API keys and GitHub credentials there. Reloader restarts Kritika after
the Secret updates.

CloudNativePG owns the `kritika` database and its two login roles on
`database/pg18vc`. The database is covered by the cluster's backups and
retained on removal. External Secrets generates the two role passwords
and persists them in the `kritika-owner` and `kritika-app` vault items
with `IfNotExists`. To rotate a password, update the vault item and
refresh its CreatedOnce ExternalSecrets in both namespaces together.
