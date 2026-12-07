# Maintainerr watch history via Miru

After Miru 2.0 is running, open **Admin → Servers** in Miru and find the
Tautulli base path for the Plex server that Maintainerr manages. Create a
dedicated API key with the `ADMIN` role in Miru.

In Maintainerr's Tautulli settings, enter `http://miru:8080/tautulli/<slug>` and
the Miru API key. Maintainerr appends `/api/v2` to the URL. Use the Kubernetes
Service directly so requests carrying the key bypass the ingress gateway.

Test the connection before saving. Verify watch-based rule results with deletion
disabled before relying on Miru's history.

[Miru compatibility API documentation](https://github.com/hononeko/miru/blob/2.0.0/docs/tautulli-api.md#maintainerr)
