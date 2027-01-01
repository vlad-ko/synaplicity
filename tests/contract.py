"""Optional schema check. Run from the repository root with Python jsonschema installed."""
import json
import subprocess

from jsonschema import Draft202012Validator


def run(*args):
    return json.loads(subprocess.check_output(["node", *args], text=True))


tool = run("--input-type=module", "-e",
           "import {tool} from './src/tool.mjs'; console.log(JSON.stringify(tool))")
for key in ("inputSchema", "outputSchema"):
    Draft202012Validator.check_schema(tool[key])
request = Draft202012Validator(tool["inputSchema"])
response = Draft202012Validator(tool["outputSchema"])
queries = [
    "READINGS FOR cause IN diagnosis ON main AS OF 3",
    "READINGS FOR cause IN diagnosis ON main AS OF 6",
    "READINGS FOR awake IN porch ON main AS OF 5",
    "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 5 WITHOUT probe",
    "FIRST SUPPORT FOR timeouts IN incident ON main AS OF 7 WITHOUT probe",
    "FIRST SUPPORT FOR departure IN depot ON main AS OF 90",
    "FIRST SUPPORT FOR awake IN porch ON main AS OF 5",
    "CHANGES IN depot ON main BETWEEN 0 AND 45",
    "CHANGES IN booking ON main BETWEEN 2 AND 19",
    "CHANGES IN porch ON main BETWEEN 0 AND 1",
    "SELECT id, change FROM porch ON main AS OF 5 WITHOUT presence WHERE change <> 'unchanged'",
    "SELECT id FROM booking ON main AS OF 8 WHERE kind <> 'source'",
    "REVIEW departure IN depot ON main AS OF 30",
    "IMPACT w1 IN depot ON fast-clock AS OF 45",
    "REVIEW agreement IN depot ON on-time AS OF 45",
    "IMPACT staff IN booking ON main AS OF 19",
    "SELECT * FROM porch ON main AS OF 5",
    "SELECT id, state FROM porch ON main AS OF 3 WHERE kind = 'reading'",
    "SELECT id, change FROM depot ON fast-clock AS OF 45 WITHOUT w1 WHERE change = 'lost'",
]
for text in queries:
    result = run("query.mjs", text)
    request.validate(result["request"])
    response.validate(result)
    assert result == run("query.mjs", json.dumps(result["request"]))
    if "readings" in result["request"]:
        assert not response.is_valid({k: v for k, v in result.items() if k != "accounts"})
        assert not response.is_valid(dict(result, accounts=[{"id":"foo","relation":"true"}]))
    else:
        assert not response.is_valid(dict(result, accounts=[]))
    if "since" in result["request"]:
        assert not response.is_valid(dict(result, rows=[{"id": "wrong"}]))
    if "select" in result["request"]:
        assert all(list(row) == result["request"]["select"] for row in result["rows"])
    assert not request.is_valid(dict(result["request"], role="admin"))
# Rules over surviving evidence add statuses, changes and two optional fields.
surviving = run("--input-type=module", "-e", """
import {history} from './src/history.mjs';
import {records, rules} from './examples/surviving.mjs';
const store = history('vault','minute');
const query = store.query(store.append({path:'main',parent:null,records}),{rules});
const at = {dataset:'vault',path:'main',asOf:1};
console.log(JSON.stringify([{...at,record:'clock'},{...at,record:'keys'},{...at,claim:'sole'},{...at,since:1},
  {...at,firstSupport:'sole'},{...at,select:['id','change'],without:'clock',where:{field:'change',value:'gained'}}].map(query)));
""")
for result in surviving:
    response.validate(result)
assert any(row.get("change") == "gained" for row in surviving[0]["rows"])
assert [row["id"] for row in surviving[-1]["rows"]] == ["out-ada", "out-ben", "out-cy"]
print(len(queries) + len(surviving), "query and response pairs passed")
