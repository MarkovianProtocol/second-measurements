import csv,sys,json,decimal,collections
D=decimal.Decimal
T='bc1p7x4aaws8t8cmmccu39kun6cajglx6ntuta7lhyxjt2cwrw4k89zqn0wley'
res={}
for m,lab in [('MAR','01-03-26'),('APR','01-04-26'),('MAY','01-05-26'),('JUN','01-06-26'),('JUL','01-07-26'),('AUG','01-08-26'),('SEP','01-09-26')]:
    api=[x for x in json.load(open(f'api/snap_{lab}.json'))['data']['snapshotDataList'] if x['coin']=='BTC'][0]
    bynet=collections.defaultdict(lambda:[D(0),D(0)])  # [self,custody]
    tgt=None
    with open(f'raw/{m}/PR01{m}26_HotCold.csv',newline='') as f:
        rd=csv.reader(f);next(rd)
        for r in rd:
            if r[0]!='BTC':continue
            bynet[r[1]][1 if r[5] else 0]+=D(r[3])
            if r[2]==T: tgt=D(r[3])
    selfsum=sum(v[0] for v in bynet.values()); cust=sum(v[1] for v in bynet.values())
    eb=D(str(api['exchangeBalance'])); tp=D(str(api['thirdPartyCustody'])); cl=D(str(api['customerLiability'])); bl=D(str(api['binanceLiability']))
    row=dict(api=api,file_bynet={k:[str(a),str(b)] for k,(a,b) in bynet.items()},file_self=str(selfsum),file_cust=str(cust),
             diff_self=str(selfsum-eb),diff_cust=str(cust-tp),target_listed=str(tgt),
             ratio_pub=str(bl/cl), ratio_minus_2000=str((bl-(tgt or 0)+(D('0.0699781') if tgt else 0))/cl) if tgt else None)
    res[m]=row
    print(m,'cl',cl,'eb',eb,'tp',tp,'bl',bl,'ratio',api['ratio'],'| file self',selfsum,'cust',cust,'Δself',selfsum-eb,'Δcust',cust-tp,'| tgt',tgt,'| ratio-adj',row['ratio_minus_2000'])
    print('   bynet',{k:(str(a),str(b)) for k,(a,b) in bynet.items()})
json.dump(res,open('compare.json','w'),indent=1)
