# Outline

Outline is available on the internal gateway at https://outline.cbannister.xyz.
Pocket ID allows members of the `admin` group to sign in.

CloudNativePG manages the `outline` database and role on `pg18vc`. VolSync
backs up attachments and Valkey data on the `outline` PVC. Valkey only listens
on the pod's loopback interface.

External Secrets generates the database password and the seed for Outline's
keys, then preserves them in the 1Password items `outline-db` and `outline-keys`.
Keep the seed when restoring Outline. Changing it would change the encryption
key and make previously encrypted database values unreadable.
