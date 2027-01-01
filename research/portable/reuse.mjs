// Exploratory follow-up. The trusted host fixes one immutable history per reader.
import {history} from '../../src/history.mjs';
import {prepareClaims} from '../../src/query.mjs';

export function prepared(batches) {
  const file=history('trial','step'), cache=new Map();
  for(const b of batches) file.append(b);
  return {read({pin,at,hide,omit}) {
    const key=JSON.stringify([pin,at,hide]);
    if(!cache.has(key)) {
      const view=file.view(pin,{allow:id=>id!==hide});
      cache.set(key,{compare:prepareClaims(view,at), saved:file.withdrawals(pin,at)});
    }
    const {compare,saved}=cache.get(key);
    return compare({without:[...new Set([...saved,...omit])]}).rows[0].after.via.slice().sort();
  }};
}
