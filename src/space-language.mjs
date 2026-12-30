// Parse one statement, without interpolating any user tokens into SQLite.
export function parseSpace(sql) {
  if (typeof sql !== 'string') throw new TypeError('Expected a statement');
  const tokens = sql.toLowerCase().match(/[a-z_][a-z_0-9]*|[0-9]+|<=|>=|\S/g) ?? [];
  let i = 0;
  function take(word) {
    if (tokens[i] !== word) return false;
    i++;
    return true;
  }
  function expect(word) {
    if (!take(word)) throw new SyntaxError('Expected ' + word);
  }
  function name() {
    if (!/^[a-z_]/.test(tokens[i] ?? '')) throw new SyntaxError('Expected identifier');
    return tokens[i++];
  }
  function integer(max = Number.MAX_SAFE_INTEGER) {
    const t = tokens[i++];
    if (!/^\d+$/.test(t) || Number(t) > max) throw new SyntaxError('Invalid integer');
    return Number(t);
  }
  function positive(max) {
    const n = integer(max);
    if (!n) throw new RangeError('Expected positive integer');
    return n;
  }
  const q = {filters:[]};
  if (take('create')) {
    expect('space');
    q.kind = 'create';
    q.name = name();
    expect('(');
    q.dims = [];
    do {
      const id = name();
      if (q.dims.some(([key])=>key===id)) throw new SyntaxError('Duplicate dimension');
      expect('range');
      expect('(');
      const size = positive(Number.MAX_SAFE_INTEGER);
      expect(')');
      q.dims.push([id,size]);
      if (q.dims.length > 256) throw new RangeError('At most 256 dimensions');
    } while (take(','));
    expect(')');
  } else {
    if (take('select')) {
      if (take('count')) {
        expect('('); expect('*'); expect(')');
        q.kind = 'count';
      } else {
        expect('*');
        q.kind = 'rows';
      }
      expect('from');
      q.name = name();
      if (take('as')) {
        expect('of'); expect('version');
        q.version = integer();
      }
    } else {
      if (take('explain')) {
        expect('impact');
        q.kind = 'preview';
      } else q.kind = 'exclude';
      expect('insert'); expect('into');
      q.name = name();
      expect('exclude');
    }
    if (take('where')) {
      do {
        const id = name(), op = tokens[i++];
        if (!['=','<','>','<=','>='].includes(op)) throw new SyntaxError('Invalid comparison');
        q.filters.push([id,op,integer()]);
      } while (take('and'));
    } else if (['exclude','preview'].includes(q.kind)) throw new SyntaxError('Expected WHERE');
    if (q.kind === 'rows') {
      expect('limit');
      q.limit = positive(1000);
    }
  }
  take(';');
  if (i !== tokens.length) throw new SyntaxError('Unexpected token ' + tokens[i]);
  return q;
}
