# Rename a tag in a whole project
`POST /api/v3/tags/rename` with the JSON body {"from": "prod", "to": "production"}
R1: Every check of the project with the tag "from" gets "to" in its place, at the same position, and the answer is 200 with {"renamed": <number of checks changed>}. Only whole tags match: "prod-eu" is left alone.
R2: If a check already has "to", it ends up with it once, not twice.
R3: "from" and "to" must be strings that are not empty and hold no white space; otherwise 400 and nothing changes.
R4: If the new tags of any check would be longer than the 500 characters the field holds, it answers 400 and changes no check at all.
R5: A read-only key gets 401. Checks of other projects are never touched.
