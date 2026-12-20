import gzip, sys, collections, math
# count distinct users and user-days per 0.5-degree cell; print top 12
f=sys.argv[1]; users=collections.defaultdict(set); ud=collections.defaultdict(set); n=0
with gzip.open(f,'rt',errors='replace') as fh:
    for line in fh:
        p=line.split('\t')
        if len(p)<4: continue
        try: lat=float(p[2]); lon=float(p[3])
        except: continue
        if lat==0 and lon==0: continue
        k=(math.floor(lat*2)/2, math.floor(lon*2)/2)
        users[k].add(p[0]); ud[k].add((p[0],p[1][:10])); n+=1
top=sorted(users,key=lambda k:-len(users[k]))[:12]
print(f, "rows",n)
for k in top: print(k, "users",len(users[k]),"userdays",len(ud[k]))
