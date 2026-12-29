// Fictional, immutable snapshots. A host can supply records from its own log.
function item(id, known, kind, text, by, refs = [], options = {}) {
  const {occurred = null, ...data} = options;
  return Object.freeze({id,known,occurred,kind,refs:Object.freeze(refs),
    data:Object.freeze({text,by,...data,requires:Object.freeze(data.requires || [])})});
}

const depot = [
  item('departure',0,'claim','A van left the depot before 21:00.','Case reviewer'),
  item('w1',10,'source','I saw a van leave at about 20:58.','Interview A, line 6',[],
    {value:1258,occurred:-2}),
  item('estimate',10,'derived','The estimate supports an early exit.','Case reviewer',['w1'],
    {rule:'before-nine-v1',supports:'departure'}),
  item('n1',17,'derived','The digest cites the interview.','Digest, paragraph 2',['w1'],
    {about:'departure'}),
  item('b1',24,'derived','The briefing repeats the digest.','Briefing, item 3',['n1'],
    {about:'departure'}),
  item('v1',45,'source','A van crosses the exit. The display reads 21:02.','Camera 2, frame 817',[],
    {value:1262,occurred:2,about:'departure'}),
  item('identity',45,'claim','The camera and witness describe the same van.','Case reviewer',[],
    {requires:['w1','v1']}),
  item('match',45,'reading','Do the accounts refer to the same vehicle?','Reader A',['w1','v1'],
    {about:'departure'})
];

// Clock rules consume minutes after midnight and minutes fast, respectively.
// A later maintenance check on main cannot enter the pinned clock scenarios.
const clocks = new Map([
  ['correct-clock-v1',([display,fast]) => display-fast],
  ['same-minute-v1',([a,b]) => a === b ? true : null],
  ['before-nine-v1',([time]) => time < 21*60 ? true : null]
]);

function calibrated(fast) {
  return [
    ...depot,
    item('h1',45,'assumption','Camera 2 runs ' + fast + ' minutes fast at frame 817.',
      'Scenario author',[],{value:fast}),
    item('adjusted',45,'derived','Adjusted camera minute after midnight.','Case reviewer',
      ['v1','h1'],{rule:'correct-clock-v1',about:'departure'}),
    item('agreement',45,'derived','The two reported minutes agree.','Case reviewer',
      ['adjusted','w1'],{rule:'same-minute-v1',about:'departure'}),
    item('frame',45,'derived','The adjusted frame supports an early exit.','Case reviewer',
      ['adjusted'],{rule:'before-nine-v1',supports:'departure'})
  ];
}

const porch = [
  item('awake',1,'claim','Kit will be awake when Mara arrives.','Reader A'),
  item('tea',1,'claim','Mara has an invitation to tea.','Reader B'),
  item('ask',1,'source','Will you still be up when I get there?','Mara'),
  item('light',2,'source','I’ll leave the porch light on.','Kit'),
  item('presence',2,'reading','Kit may be answering yes indirectly.','Reader A',
    ['ask','light'],{supports:'awake'}),
  item('okay',3,'source','Okay.','Mara',[],{about:'awake'}),
  item('custom',4,'source','When I leave the porch light on, there’s tea for you.',
    'Kit, one month earlier',[],{occurred:0}),
  item('invitation',4,'reading','The earlier offer may still hold.','Reader B',
    ['light','custom'],{supports:'tea'}),
  item('timer',5,'source','I switched the light to a timer last week.','Kit'),
  item('qualification',5,'reading','The timer gives another explanation for the light.',
    'Reader B',['timer','light'],{about:'awake'})
];

const booking = [
  item('vendor',1,'claim','Only the vendor plan remains among the three listed.','Planner'),
  item('book',2,'source','Book Friday.','Buyer'),
  item('request',3,'source','The booking was sent to scheduling.','Scheduling log'),
  item('noon',9,'source','The scheduler released the Monday backup at noon for submitted bookings.',
    'Scheduling log'),
  item('monday',9,'derived','Monday is no longer available.','Scheduling policy v1',
    ['book','request','noon'],{about:'vendor'}),
  item('demand',11,'source','Approve our crew now.','Supplier',[],{about:'vendor'}),
  item('site',17,'source','An in-house lead has to be on site.','Staffing policy'),
  item('staff',19,'source','Neither lead can be there Friday.','Staffing report'),
  item('friday',19,'derived','The in-house Friday plan is closed.','Staffing policy v1',
    ['site','staff'],{about:'vendor'}),
  item('closures',19,'derived','Both in-house options are closed.','Planner',
    ['monday','friday'],{supports:'vendor'})
];

// Each source reports an observation. An echo adds context, never a second observation.
const incident = [
  item('timeouts',0,'claim','A checkout request timed out.','Incident lead'),
  item('probe',1,'source','Checkout probe timed out at 10:01.','Monitor, sample 17',[],
    {occurred:1,supports:'timeouts'}),
  item('page',2,'derived','Alert repeats sample 17.','Pager',['probe'],{about:'timeouts'}),
  item('rollback',5,'source','Rollback started at 10:05.','Deployment log'),
  item('trace',7,'source','An independent checkout trace shows a timeout at 10:03.',
    'Trace export, request 32',[],{occurred:3,supports:'timeouts'})
];

// Both reviewers see the same facts. The citations record their reasons.
const diagnosis = [
  item('cause',0,'claim','What caused checkout to slow down?','Incident lead'),
  item('flag',1,'source','The new retry policy went live.','Release log'),
  item('queue',2,'source','The queue reached 900 jobs.','Queue monitor'),
  item('delay',3,'source','Checkout took eight seconds.','Request trace'),
  item('retry-load',4,'reading','More retries may have filled the queue.','Developer',
    ['flag','queue','delay'],{about:'cause'}),
  item('capacity',6,'reading','The queue may have reached the limit of our worker capacity.',
    'SRE',['queue','delay'],{about:'cause'})
];

const catalog = new Map();
function register(name,revision,unit,records,rules = new Map(),start = 0) {
  catalog.set(name,{revision,unit,records:Object.freeze(records),rules,start,
    mode:start ? 'hypothetical' : 'record'});
}
const minutes = 'minutes since 21:00';
register('depot/main','depot-v2',minutes,[...depot,
  item('check',90,'source','The camera was on time at a later check.','Maintenance log',[],
    {occurred:89,about:'departure'})
],clocks);
register('depot/fast-clock','depot-v2',minutes,calibrated(4),clocks,45);
register('depot/on-time','depot-v2',minutes,calibrated(0),clocks,45);
register('diagnosis/main','diagnosis-v1','minute',diagnosis);
register('incident/main','incident-v1','minutes since 10:00',incident);
register('porch/main','porch-v1','disclosure',porch);
register('booking/main','booking-v1','turn',booking);

export const examples = [...catalog.keys()];
export function scope(grants, permitted = () => true) {
  const allowed = new Set(grants);
  return (dataset,path) => {
    const key = dataset + '/' + path;
    if (!allowed.has(key) || !catalog.has(key)) return null;
    const view = catalog.get(key);
    return {...view,rules:new Map(view.rules),allow:id => permitted(key,id)};
  };
}
