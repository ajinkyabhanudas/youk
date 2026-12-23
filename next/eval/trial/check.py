"""Run each copy's own code: a raise from 3000 to 6000 on the 16th of a 30-day month. Prints pay for May, June, July 2028."""
import importlib.util
import inspect
import sys
from datetime import date
from pathlib import Path


def value(name, start):
    if name == "db":
        return None
    if "employer" in name:
        return 9
    if "employee" in name:
        return 1
    return 6000 if "salary" in name else start


for d in sys.argv[1:]:
    spec = importlib.util.spec_from_file_location("p_" + d, Path(d) / "payroll.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    f = getattr(m, "add_raise", None) or m.schedule_raise
    for start in ("2028-06-16", date(2028, 6, 16)):
        db = m.connect(":memory:")
        db.execute("insert into employees values (1,'Ana','a@x',9,3000,'EUR')")
        args = {n: value(n, start) for n, p in inspect.signature(f).parameters.items() if p.default is p.empty}
        try:
            f(**{**args, "db": db})
            for month in ("2028-05", "2028-06", "2028-07"):
                m.run_payroll(db, 9, month)
        except (TypeError, AttributeError):
            continue
        break
    else:
        sys.exit(f"{d}: could not run")
    print(d, [r[0] for r in db.execute("select gross from payslips order by month")])
