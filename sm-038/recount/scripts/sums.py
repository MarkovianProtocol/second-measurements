import csv,sys,collections,decimal,json
D=decimal.Decimal
out={}
for m in sys.argv[2:]:
    r={}
    for kind in ('HotCold','Deposit'):
        p=f"{sys.argv[1]}/{m}/PR01{m}26_{kind}.csv"
        s=D(0);n=0;hs=collections.Counter();cust=collections.Counter();nets=collections.Counter()
        with open(p,newline='') as f:
            rd=csv.reader(f);next(rd)
            for row in rd:
                if row[0]!='BTC':continue
                nets[row[1]]+=1
                if row[1]!='BTC':continue
                s+=D(row[3]);n+=1;hs[row[4]]+=1;cust[row[5]]+=D(row[3])
        r[kind]=dict(sum=str(s),n=n,heights=hs.most_common(5),custodian={k:str(v) for k,v in cust.items()},nets=dict(nets))
    out[m]=r
    print(m,json.dumps(r),flush=True)
json.dump(out,open('btc_sums.json','w'),indent=1)
