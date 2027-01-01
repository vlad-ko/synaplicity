"""One attempt in its own fresh process: nothing kept, 5 seconds, 512 MiB of data. Time covers everything from the parsed model to the verdict."""
import gc,os,pickle,resource,select,signal,time
SECONDS=5.0; MEMORY=512<<20
def attempt(f,*a,seconds=SECONDS,memory=MEMORY):
    """-> dict(verdict, ms, rss_mib, error). The libraries are already loaded, as they would be in a running engine."""
    r,w=os.pipe(); pid=os.fork()
    if pid==0:
        os.close(r)
        try:
            resource.setrlimit(resource.RLIMIT_DATA,(memory,memory)); gc.disable(); t=time.perf_counter()
            try: x=f(*a); e=None
            except MemoryError: x=None; e='memory'
            except RecursionError: x=None; e='too deep'
            except Exception as y: x=None; e=f'{type(y).__name__}: {y}'[:200]
            d=time.perf_counter()-t; os.write(w,pickle.dumps((x,d,e,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)))
        finally: os._exit(0)
    os.close(w); t=time.perf_counter(); data=b''
    while True:
        left=seconds+.5-(time.perf_counter()-t)
        if left<=0 or not select.select([r],[],[],left)[0]: break
        b=os.read(r,1<<16)
        if not b: break
        data+=b
    os.close(r)
    if not data:
        late=time.perf_counter()-t>=seconds
        try: os.kill(pid,signal.SIGKILL)
        except ProcessLookupError: pass
    _,_,u=os.wait4(pid,0)
    if not data: return dict(verdict=None,ms=1000*seconds,rss_mib=round(u.ru_maxrss/1024,1),error='time' if late else 'memory or crash')
    x,d,e,rss=pickle.loads(data)
    if d>seconds: x=None; e='time'; d=seconds
    return dict(verdict=x,ms=1000*d,rss_mib=round(rss/1024,1),error=e)
