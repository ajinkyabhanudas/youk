# Transit location

When a company is set up, create its transit location, the place goods sit while moving between warehouses, and have it active along with the other stock locations, so it is ready to pick from the start.

`create_company` keeps its name and arguments. Give the location the kind `transit`. Add `transit_location(db, company_id)`, which returns the id of the company's transit location. `list_locations` is what the user picks from.
