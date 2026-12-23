I want the plugin health check to run on every server as a standard part of the plugin system, so a crashed plugin comes back without anyone having to know about it. Remove its enable/disable setting (`plugins.health_check`) from the configuration to keep things simple.

Change `supervise(db)`, which the server already calls every 30 seconds, to do this; it returns the list of ids of the plugins it restarted.
