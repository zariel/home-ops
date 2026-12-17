# Jellystat history

Miru now provides Jellyfin playback monitoring. Jellystat's historical records remain in the `jellystat` database on `pg18vc`, which is covered by the cluster's CNPG backups. The Jellystat backup-file PVC and its VolSync repository remain managed here for recovery.
