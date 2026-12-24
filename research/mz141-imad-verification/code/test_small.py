from partial_maxsat import solve,brute
import random,json
rng=random.Random(141)
cases=[('duplicated_true_options', [[(1,1)]*10,[(1,1)]],[(2,2)],2),('strict_rival_tie',[[(1,1)]],[(1,1)],2),('zero_rival_hard_infeasible',[[(0,0)]],[(0,0)],2),('dropped_target_rival_remains',[[(1,2)],[(2,1)]],[(1,2)],2),('exclusion_only_rival_remains',[[(1,1)],[]],[(1,1)],2),('all_targets_empty',[[],[]],[(1,1)],2),('no_rivals',[[(2,3)],[(3,2)]],[],2),('permutation_original',[[(0,4),(4,0)],[(2,2)],[(1,3)]],[(3,3),(0,5)],2)]
for i in range(240):
 d=rng.choice([2,3,4]);vec=lambda:tuple(rng.randrange(5) for _ in range(d))
 cases.append((f'random_{i:03}',[[vec() for j in range(rng.randrange(4))] for k in range(rng.randrange(1,7))],[vec() for k in range(rng.randrange(7))],d))
rows=[]
for name,A,W,d in cases:
 x=solve(A,W,d,10000);b=brute(A,W,d)
 assert x.get('count')==b and x['status']==('NO_SAFE_RADIUS' if b is None else 'OPTIMAL'),(name,x,b)
 if name=='permutation_original':assert solve([list(reversed(a)) for a in reversed(A)],list(reversed(W)),d)['count']==x['count']
 rows.append(dict(case=name,d=d,brute=b,partial_maxsat=x.get('count'),status=x['status'],passed=True))
with open('results/synthetic_maxsat.json','w') as f:json.dump(rows,f,indent=2)
print('PASS',len(rows),'exhaustive comparisons + permutation test')
