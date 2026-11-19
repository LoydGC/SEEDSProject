import sys, json, time, os
sys.path.insert(0,'/mnt/project-files/reopt/api_notebook')
import requests, reopt_client as c
log=[]
orig=requests.request
def logged(method,url,**kw):
    t=time.time(); r=orig(method,url,**kw)
    h={k:('<redacted>' if k.lower()=='x-api-key' else v) for k,v in kw.get('headers',{}).items()}
    log.append(dict(method=method,url=url,req_headers=h,status=r.status_code,ctype=r.headers.get('content-type'),secs=round(time.time()-t,2),
        ratelimit_remaining=r.headers.get('x-ratelimit-remaining'),body_len=len(r.content),
        resp_status_field=(r.json().get('status') if r.headers.get('content-type','').startswith('application/json') and isinstance(r.json(),dict) else None)))
    return r
requests.request=logged
sc=c.load_preset('englewood_abb6_b_itc_sr_mgc_5pct')
t0=time.time()
u=c.submit(sc)
print('run_uuid',u,flush=True)
res=c.poll(u,interval=10)
print('elapsed',round(time.time()-t0,1))
json.dump(res,open(sys.argv[1]+'/live_results.json','w'),indent=1)
json.dump(log,open(sys.argv[1]+'/live_http_log.json','w'),indent=1)
print(json.dumps(c.summarize(res),indent=1))
