import {history} from './history.mjs';

// Drivers are synchronous and already bound to one dataset and unit.
// transaction must hold the writer lock until commit or rollback completes.
export function openBackend(driver,dataset,unit) {
  let cache=history(dataset,unit);
  function load(target) {
    driver.scan(target.size,(revision,commit)=>{
      if(revision!==target.size+1) throw new Error('Missing history revision');
      target.append(commit);
    });
    return target;
  }
  function append(commit) {
    try {
      return driver.transaction(()=>{
        load(cache);
        const revision=cache.append(commit);
        driver.insert(revision,cache.commit(revision));
        return revision;
      });
    } catch(error) {
      // Includes a failure to publish after a successful insert.
      cache=history(dataset,unit);
      throw error;
    }
  }
  return Object.freeze({append,load:()=>load(history(dataset,unit)),close:()=>driver.close()});
}

// Disposable reference driver. Useful for replay tests and local experiments.
export function openMemory(dataset,unit) {
  const commits=[];
  let closed=false;
  function check(){if(closed) throw new Error('Backend closed');}
  return openBackend({
    scan(after,visit){
      check();
      for(let i=after;i<commits.length;i++) visit(i+1,commits[i]);
    },
    transaction(work){
      check();
      const before=commits.length;
      try {return work();}
      catch(error){commits.length=before;throw error;}
    },
    insert(revision,commit){
      if(revision!==commits.length+1) throw new Error('Unexpected revision');
      commits.push(commit);
    },
    close(){closed=true;commits.length=0;}
  },dataset,unit);
}
