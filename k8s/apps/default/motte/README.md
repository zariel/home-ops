# Motte dry run

Maintainerr remains responsible for cleanup. Motte v0.2.0 reads Miru, Radarr and Sonarr every six hours. The pod sets `MOTTE_DRY_RUN=true`, and its Cilium policy only permits HTTP GET to those services. The deployment has no persistent grace state.

The two rules in [the Helm release](app/helmrelease.yaml) model the active Maintainerr request collections with a 30-day grace period. Miru combines playback across servers. An unplayed item needs both its latest file and its latest request to exceed the age threshold because the worker cannot read Seerr’s download time. A partial play prevents an unplayed match. For played movies, require a completed view and 30 days since any playback. Omit the played-show branch until the worker can verify that Sonarr marks the series ended and the requester finished every episode.

The excluded requester is private configuration derived from a linked Miru account. The namespace reconciliation decrypts `exclusion.secret.sops.yaml` so Flux can substitute the identifier into both rules. If the account is recreated, verify the linked profiles and update the encrypted identifier. API credentials come from External Secrets. Miru stores its Seerr connection separately.

Miru 2.7.0 cannot list a show’s episodes on Silo. A show with a live Silo target can fail evaluation, which makes a scan report failure even when movie decisions are available. Check per-scope summaries and errors before interpreting the results.
