// The case author supplies the alibis and their dependencies.
// Each route needs all its inputs. Any surviving route supports an alibi.
import {reader} from '../../src/query.mjs';

export const people = ['Ada', 'Ben', 'Cy', 'Dee', 'Eli'];
export const sources = [
  ['clock', 'Station clock', 'Every station device took its time from this clock.'],
  ['gate', 'Gate scan', 'Ada entered the north terminal.'],
  ['lift', 'Lift camera', 'Ada appeared in the north lift.'],
  ['ticket', 'Ticket machine', 'Ben bought a fare in the north hall.'],
  ['locker', 'Locker log', 'Cy opened a locker in the north hall.'],
  ['cafe', 'Café camera', 'Dee appeared in the north café.'],
  ['call', 'Live broadcast', 'An independently timed live interview places Dee across town from the vault.'],
];
const routes = [
  ['Ada', 'gate'], ['Ada', 'lift'], ['Ben', 'ticket'],
  ['Cy', 'locker'], ['Dee', 'cafe'], ['Dee', 'call']
];
const by = 'Case file';
const records = [
  ...people.map(name => ({id:name.toLowerCase(), kind:'claim', known:1,
    data:{by, text:name + ' was elsewhere at 21:10'}})),
  ...sources.map(([id, label, text]) => ({id, kind:'source', known:1, data:{by:label,text}})),
  ...routes.map(([name, id]) => ({
    id:'via-' + id, kind:'derived', known:1,
    refs:id === 'call' ? [id] : [id, 'clock'],
    data:{by, text:name + ' has a timed alibi via ' + id, supports:name.toLowerCase()}
  }))
];
const run = reader((dataset, path, at) =>
  dataset === 'platform' && path === 'main' && at === 1
    ? {revision:'platform-v1', unit:'disclosure', start:1, mode:'record',
       records, rules:new Map(), allow:() => true}
    : null);

export function investigate(without) {
  if (without !== undefined && !sources.some(([id]) => id === without))
    throw new RangeError('Choose one of the listed sources');
  const request = {dataset:'platform', path:'main', asOf:1,
    where:{field:'kind',value:'claim'},
    ...(without === undefined ? {select:['id','state']} : {without, select:['id','before','after','change']})};
  const result = run(request);
  const alibis = result.rows.map(row => ({
    name:people.find(name => name.toLowerCase() === row.id),
    supported:(row.after ?? row.state).status === 'supported',
    routes:(row.after ?? row.state).via.map(id => id.slice(4)),
    change:row.change ?? 'unchanged'
  }));
  return {alibis, result};
}
