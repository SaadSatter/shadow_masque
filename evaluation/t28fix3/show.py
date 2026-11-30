import json
import sys

for f in sys.argv[1:]:
    d = json.load(open(f))
    print(f.split("/")[-1], {k: v for k, v in d.items() if k not in ("sha_first_seed", "rows")})
