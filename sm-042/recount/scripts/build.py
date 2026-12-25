import csv, datetime as dt, sys, json
base = './data/'
# board slug -> meta tracker slug (manual title match, reviewed by hand)
M = {
'fb-lxnfad5f':'vigilante-violence-in-haiti','fb-uk2rus24':'polish-post-targeting-trans-people','ig-zj7j6d28':'holocaust-denial',
'fb-gw8by1y3':'president-biden-altered-video','fb-j8ybq5er':'sudan-conflict-with-weapons','ig-6bz783wq':'iranian-woman-confronted-on-street-case',
'fb-ofs963dz':'politicians-comments-on-demographic-changes','pao-lopp03uk':'shaheed-pao','bun-kj6lo858':'greek-2023-elections-campaign-cases',
'fb-14uy7pvn':"sudan's-rapid-support-forces",'bun-ij9kg9e9':'australian-electoral-commission-bundle','fb-j3fc7xx9':'news-documentary-on-child-abuse-in-pakistan',
'bun-7e941o1n':'explicit-ai-images','bun-86tj0rk5':'from-the-river-to-the-sea-bundle','th-nc063kad':'statements-about-japanese-pm',
'ig-wxhs8uei':'pakistan-political-candidate-accused-of-blasphemy','bun-fjipx1xo':'criminal-allegations-on-nationality','ig-3r8rqiaq':'iranian-makeup-video-child-marriage',
'fb-ouuwkhko':'homophobic-violence-west-africa','bun-zr5os2ko':'footage-of-terrorist-attack-in-moscow','bun-1ynnk264':'gender-identity-debate-videos',
'bun-6aqh31t6':'posts-supporting-uk-riots-bundle','bun-e1ycxi7e':'posts-displaying-south-africa-apartheid-era-flag','bun-lj939ea3':'criticism-eu-migration-policies',
'fb-28m1tlxl':'content-targeting-human-rights-defender-in-peru','bun-s8141rab':'images-of-partially-nude-indigenous-woman','fb-o7ai7uax':'ai-manipulated-video-promoting-gambling',
'bun-ffwzayk3':'symbols-adopted-by-dangerous-organizations','fb-bu05syro':'alleged-audio-call-to-rig-elections-iraqi-kurdistan','bun-rn8jimnx':'videos-of-teachers-hitting-children',
'ig-iluw7oy1':'poem-about-political-protest-argentina','bun-r5mzuwzm':'posts-sharing-speeches-in-syrian-conflict','bun-9c46kkks':'reporting-somaliland-current-affairs',
'bun-ljfrc0vq':'eating-disorder-awareness','fb-v6y3g1dv':'protest-footage-paired-pro-duterte-chants','bun-63gbjx9k':'puppies-seemingly-for-sale',
'fb-o65b8pn7':'comment-on-kenyan-politics-using-designated-slur','fb-zvbq9863':'taiwan-job-scam-warning','bun-rahty4f1':'emojis-targeting-black-people',
'fb-46usuh23':'ai-generated-video-in-iran-israel-conflict','pao-007g5zuv':'community-notes-pao','fb-lx3cuy5o':'passport-biodata-shown-in-news-reporting',
'ig-4ueqal8u':'reported-ai-generated-sexualized-video','bun-aposszxq':'posts-condemning-bus-harassment','fb-40oc4fcm':'ai-generated-video-female-campaigner',
'fb-92ioq88s':'ai-video-faking-uk-politicians-immigration-views'}
B = {r['slug']: r for r in csv.DictReader(open(base+'board.csv'))}
T = {}
for r in csv.DictReader(open(base+'tracker_rows.csv')):
    k = r['href'].rstrip('/').split('/')[-1].lower(); T.setdefault(k, []).append(r)
def pdate(s):
    for f in ('%d %B %Y', '%d %b %Y'):
        try: return dt.datetime.strptime(s.strip(), f).date()
        except ValueError: pass
    raise ValueError(s)
out = []
for s, ms in M.items():
    b = B[s]; recs = T.get(ms, [])
    ds = sorted(set(pdate(r['date_60day']) for r in recs))
    pub = dt.date.fromisoformat(b['pub_date'])
    resp = ds[0] if ds else None
    out.append(dict(board_slug=s, title=b['title'], case_no=b['case_no'], pub_date=pub.isoformat(), meta_slug=ms, n_recs=len(recs),
        resp_date=resp.isoformat() if resp else '', resp_dates_distinct='|'.join(d.isoformat() for d in ds),
        days=(resp-pub).days if resp else '', board_url=b['url'] or f'https://www.oversightboard.com/decision/{s}/',
        meta_url=f'https://transparency.meta.com/oversight/oversight-board-cases/{ms}/'))
out.sort(key=lambda r: r['pub_date'])
w = csv.DictWriter(open(base+'../recount_rows.csv', 'w'), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for r in out: print(r['pub_date'], r['resp_date'], r['days'], r['n_recs'], r['resp_dates_distinct'] if '|' in r['resp_dates_distinct'] else '', r['title'][:50])
print(len(out), 'late:', sum(1 for r in out if r['days'] != '' and r['days'] > 60), 'missing:', sum(1 for r in out if r['days'] == ''))
