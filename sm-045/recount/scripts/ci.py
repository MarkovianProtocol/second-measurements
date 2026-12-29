# public CircleCI v1.1 build list per repo, main branch only
import json,subprocess,time,sys
for l in sys.argv[1:]:
    out=[]
    for off in range(0,3000,100):
        r=subprocess.run(['curl','-s','-m','60','-A','second-measurements/1.0',f'https://circleci.com/api/v1.1/project/github/CircleCI-Public/cimg-{l}/tree/main?limit=100&offset={off}&shallow=true'],capture_output=True,text=True).stdout
        try:d=json.loads(r)
        except Exception:print(l,off,r[:200]);break
        if not isinstance(d,list) or not d:print(l,off,str(d)[:200]);break
        out+=[dict(n=b['build_num'],sha=b['vcs_revision'],status=b['status'],start=b['start_time'],stop=b['stop_time'],job=(b.get('workflows') or {}).get('job_name'),wf=(b.get('workflows') or {}).get('workflow_name'),subj=b.get('subject')) for b in d]
        if out[-1]['start'] and out[-1]['start']<'2024-12-15':break
        time.sleep(1.5)
    json.dump(out,open(f'raw/ci/{l}.json','w'),indent=0);print(l,len(out),out[-1]['start'] if out else None,flush=True)
