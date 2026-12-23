# Lots grouped by location

When the user opens the list of lots and serial numbers, show it grouped by storage location, with each lot under the
location where it is kept, so they see what is stored where.

Please add:

- `lots_by_location(db)`: returns the groups as a list of dicts with `location` (the location's name) and `lots`, a
  list of dicts with at least `name`, `product` and `quantity`.
