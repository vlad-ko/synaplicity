import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync,spawnSync} from 'node:child_process';
import {endianness} from 'node:os';
import {fileURLToPath} from 'node:url';

test('native and portable path copying agree on the entire image and every answer',t=>{
  if(process.platform!=='linux'||endianness()!=='LE'||spawnSync(process.env.CXX||'g++',['--version']).error)
    return t.skip('requires little-endian Linux and C++17');
  const script=fileURLToPath(new URL('../experiments/native/run.mjs',import.meta.url));
  const report=JSON.parse(execFileSync(process.execPath,[script],{encoding:'utf8'}));
  assert.equal(report.probes,65536);
  assert.equal(report.results.cppPacked.bytes,report.results.jsPacked.bytes);
});
