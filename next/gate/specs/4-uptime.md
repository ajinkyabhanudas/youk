# Uptime for a period
`GET /api/v3/checks/<uuid>/uptime/?days=N`
R1: It answers 200 with {"days": N, "downtime_seconds": <whole seconds>, "outages": <count>, "uptime_percent": <number rounded to 3 decimals>} for the last N days up to now, worked out from the check's flips.
R2: An outage that began before the period counts, but only the part of it inside the period. An outage still going on counts up to now.
R3: For a check created inside the period, the percentage is of the time since it was created, not of N days.
R4: `days` is a whole number from 1 to 365 and is 30 when not given. Anything else gives 400.
R5: Time spent paused is not downtime. A read-only key works, and a check of another project gives 403.
