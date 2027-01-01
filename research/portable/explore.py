"""Use the same generator and checks for a post hoc within-engine comparison."""
from pathlib import Path
p = Path('run.mjs').read_text()
p = "import {prepared} from './reuse.mjs';\n" + p
p = p.replace('[direct,relational,synaplicity]', '[synaplicity,prepared]').replace('round<3','round<2')
p = p.replace('const broken=load()', '''const stale=load();
  delete stale[2].records[0].data.retracts;
  assert(complete(stale)); // IDs still match but the correction was lost.
  const fingerprint=data=>createHash("sha256").update(JSON.stringify(data)).digest("hex");
  const pinned=fingerprint(batches);
  assert.equal(fingerprint(load()),pinned);
  assert.notEqual(fingerprint(stale),pinned);
  for(const method of [direct,relational,synaplicity,prepared]) {
    const reader=method(stale);
    assert.deepEqual(reader.read({pin:3,at:3,hide:'none',omit:[domain[1]]}),['independent']);
    reader.close?.();
  }
  const broken=load()''')
p = "import {createHash} from 'node:crypto';\n" + p
Path('explore.mjs').write_text(p)
