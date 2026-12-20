"""Timing shared by the discovery workflows, the scan badge and the site."""

# Match the scheduled starts at 00:07 and 12:07 UTC. Allow an extra hour for delays.
INTERVAL_HOURS = 12
STALE_AFTER_HOURS = INTERVAL_HOURS + 1
