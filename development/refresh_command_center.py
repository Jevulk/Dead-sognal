"""Refresh the command center snapshot from local checked-out repository data."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parent
names=["design_review_tracker","requirements","program_backlog","assignment_queue","status","approved_roadmap","baseline_priority_audit","release_registry"]
data={n:json.loads((root/(n+".json")).read_text()) for n in names}
p=root/"command_center.html"
s=p.read_text()
payload=json.dumps(data,ensure_ascii=False).replace("<",r"\u003c")
s,n=re.subn(r'(<script id="data" type="application/json">).*?(</script>)',lambda m:m[1]+payload+m[2],s,flags=re.S)
assert n==1
p.write_text(s)
print("Command center refreshed")
