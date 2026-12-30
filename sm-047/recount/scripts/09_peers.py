import urllib.request,json,time
for h in 'www.githubstatus.com status.circleci.com status.gitlab.com www.cloudflarestatus.com status.datadoghq.com status.launchdarkly.com status.vercel.com www.vercel-status.com www.netlifystatus.com status.hashicorp.com status.snyk.io status.jfrog.io www.buildkitestatus.com bitbucket.status.atlassian.com jira-software.status.atlassian.com status.twilio.com status.travis-ci.com status.octopus.com www.dockerstatus.com status.newrelic.com status.pagerduty.com status.npmjs.org status.split.io status.sonarqube.com'.split():
  try:
    d=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://{h}/api/v2/incidents.json',headers={'User-Agent':'second-measurements/1.0'}),timeout=30).read())['incidents']
    json.dump(d,open(f'raw/peer_{h}.json','w'))
    done=[i for i in d if i['status'] in('resolved','postmortem')]
    print(f"{h:36} closed={len(done)} with postmortem={sum(i['status']=='postmortem' for i in done)} oldest={d[-1]['created_at'][:10] if d else '-'}")
  except Exception as e: print(h,'ERR',str(e)[:60])
  time.sleep(1)
