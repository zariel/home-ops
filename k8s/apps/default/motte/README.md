# Motte dry run

Maintainerr remains responsible for cleanup. Motte reads Miru, Radarr and Sonarr every six hours. The pod sets `MOTTE_DRY_RUN=true`, and its Cilium policy only permits HTTP GET to those services. The deployment has no persistent grace state.

The two rules in [the Helm release](app/helmrelease.yaml) model the active Maintainerr request collections with a 30-day grace period. Miru combines playback across servers. With no completed view, movies become eligible after 60 days of availability and shows after 30 days. Miru can use the Seerr media update time if the download time is missing.

Once someone finishes a movie or episode, wait 30 days from the latest completed view. Partial plays do not reset that clock. A watched show must also have ended in Sonarr, and at least one requester must have finished every file-backed episode. This depends on consistent season and episode numbering between Sonarr and the media servers.

The excluded requester is private configuration derived from a linked Miru account. The namespace reconciliation decrypts `exclusion.secret.sops.yaml` so Flux can substitute the identifier into both rules. If the account is recreated, verify the linked profiles and update the encrypted identifier. API credentials come from External Secrets. Miru stores its Seerr connection separately.

Miru 2.7.0 cannot list a show’s episodes on Silo. Motte reads Silo’s episode history once per scan and uses Sonarr for the episode inventory. Check per-scope summaries for unresolved items and stale Miru targets (`missing_target`). Those items are skipped.
