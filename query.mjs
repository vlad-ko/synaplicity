import {reader} from './src/query.mjs';
import {scope, examples} from './examples/catalog.mjs';

const args = process.argv.slice(2);
const pretty = args[0] === '--pretty';
if (pretty) args.shift();
try {
  if (args.length !== 1) throw new Error('Usage: node query.mjs [--pretty] "statement or JSON object"');
  const query = reader(scope(examples));
  const input = args[0].trim();
  const result = query(input.startsWith('{') ? JSON.parse(input) : input);
  console.log(JSON.stringify(result,null,pretty ? 2 : 0));
} catch (error) {
  console.error(JSON.stringify({error:error.message}));
  process.exitCode = 1;
}
