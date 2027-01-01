# Copy a check through the API
`POST /api/v3/checks/<uuid>/copy`
R1: It creates a check in the same project and answers 201 with the new check, in the same form as the create call. The name and slug are made as the web page's copy button makes them, long names and slugs included.
R2: Everything about how the check works is copied: description, tags, schedule or timeout, grace, time zone, methods, manual resume, all the filters and keywords, and its integrations.
R3: History is not copied: the new check has status "new", no pings and no last ping.
R4: If the project has no checks left in its plan, it answers 403 and creates nothing.
R5: A check of another project gives 403, a read-only key gives 401, and neither creates anything.
