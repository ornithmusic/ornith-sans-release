"""Reproduce exact reviewed eth+dong metric output from the clean source
raw and ten predecessor roles; source-derived localized counter correction,
contour reversal and two-glyph integration with byte-exact hash guards.
No installed or persisted font binaries are used or delivered."""
import argparse,array,copy,hashlib,json,os,pathlib,sys,zipfile,xml.etree.ElementTree as ET
from importlib.metadata import version
from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import SFNTWriter
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib.iup import iup_delta
from fontTools.misc.roundTools import otRound
from fontTools.misc.fixedTools import floatToFixedToFloat
P=pathlib.Path;H=lambda p:hashlib.sha256(P(p).read_bytes()).hexdigest();B=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(P(p).read_text())
import shutil,stat,subprocess
E=P(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--vietnamese',type=P,required=True);ap.add_argument('--out',type=P,required=True);a=ap.parse_args()
assert os.environ.get('GITHUB_ACTIONS')=='true'
root=P(os.environ['RUNNER_TEMP']).resolve();V=a.vietnamese.resolve();O=a.out.resolve();W=E
assert root in V.parents and root in O.parents and V!=O and not O.exists()
R=J(E/'hosted-recipe.json')
assert H(__file__)==R['script_sha256'] and all(version(k)==v for k,v in R['pins'].items())
for n,h in R['controls'].items():assert H(E/n)==h,n
base=V/'final';prior=J(base/'Portable-Final-Adapter-Receipt.json');assert prior['status']=='PASS_PORTABLE_FINAL_PRODUCTION_EXACT_ALL_TEN_SOURCE_REBUILT_COMPARATORS'
assert prior['source_tree_sha256']==R['parent_tree_sha256'] and prior['source_count']==32347 and len(prior['verified_source_built_comparator_roles'])==10
assert prior['all_comparator_hashes_unchanged'] and prior['source_unchanged']
A=V/'accepted-reconstruction';N=V/'nested'
ar=J(A/'Accepted-Dependency-Reconstruction-Receipt.json');nr=J(N/'Nested-Dependency-Reconstruction-Receipt.json')
assert ar['status']=='PASS_EIGHT_COMPARATORS_FROM_SOURCE_ONLY' and ar['same_hosted_workflow_fresh_accepted_and_isolated_outputs'] and ar['preexisting_comparator_inputs']==0
assert nr['status']=='PASS_TWO_NESTED_COMPARATORS_FROM_SOURCE_ONLY' and nr['all_ten_comparator_roles_reconstructed']
roles=prior['verified_source_built_comparator_roles'];roots={'accepted-reconstruction':A,'nested-reconstruction':N}
for role in roles:assert H(roots[role['source_root_argument']]/role['relative_generated_path'])==role['expected_sha256']
S=base/'Sources'
def tree(path):return {str(f.relative_to(path)):H(f) for f in path.rglob('*') if f.is_file()}
def seal(t):return B(''.join(k+'\0'+t[k]+'\n' for k in sorted(t)).encode())
parent=tree(S);assert len(parent)==32347 and seal(parent)==R['parent_tree_sha256']
assert shutil.disk_usage(root).free>2*10**9 and os.statvfs(root).f_favail>100000
O.mkdir(mode=0o700);C=O/'clean';C.mkdir();new=C/'new';new.mkdir();candidate_src=new/'Sources';shutil.copytree(S,candidate_src)
with zipfile.ZipFile(E/'source-delta.zip') as z:
 names=z.namelist();assert len(names)==len(set(names))==27
 manifest=json.loads(z.read('Eth-Source-Delta-Manifest.json'));changes=manifest['changed']
 assert manifest['parent_source_sha256']==R['parent_archive_sha256'] and manifest['candidate_source_sha256']==R['candidate_archive_sha256'] and manifest['parent_tree_sha256']==R['parent_tree_sha256'] and manifest['candidate_tree_sha256']==R['candidate_tree_sha256']
 assert len(changes)==26 and set(names)=={'Eth-Source-Delta-Manifest.json'}|{'Sources/'+k for k in changes}
 for k,v in changes.items():
  p=P(k);name='Sources/'+k;zi=z.getinfo(name)
  assert not p.is_absolute() and '..' not in p.parts and p.name=='uni00F_0.glif' and not zi.is_dir() and not stat.S_ISLNK(zi.external_attr>>16)
  assert parent[k]==H(candidate_src/p)==v['before_sha256'];b=z.read(name);assert B(b)==v['after_sha256'];(candidate_src/p).write_bytes(b)
cur=tree(candidate_src);assert len(cur)==32347 and seal(cur)==R['candidate_tree_sha256'] and {k for k in parent if parent[k]!=cur[k]}==set(changes)
raw=V/'controls/adapter/controls/raw'
for k,h in R['raw_tooling'].items():assert H(raw/k)==h,k
subprocess.run([sys.executable,str(raw/'build_raw_p9.py'),'--sources',str(candidate_src),'--out',str(new/'Raw-Inputs')],check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONHASHSEED':'0'})
assert tree(candidate_src)==cur and tree(S)==parent
for s,v in R['slopes'].items():assert H(new/'Raw-Inputs'/v['name'])==v['actual_source_raw_sha256']
for n in ['Localized','Rebound','Eth','DongHistorical','Dong','Combined']:(O/n).mkdir()
def read_base(name):
 p=P(name);assert p.parts[0]=='Sources' and '..' not in p.parts
 k=str(P(*p.parts[1:]));assert H(S/k)==parent[k];return (S/k).read_bytes()
g='uni00F0';d='uni20AB';rec={'status':'IN_PROGRESS','slopes':{},'input_font_binaries_from_prior_runs':0,'no_promotion':True,'warnings_waived':0,'full_final_package_run':False}
def save():(O/'Hosted-Combined-Source-Only-Replay-Receipt.json').write_text(json.dumps(rec,indent=2)+'\n')
def coords(f,g):return f['glyf']._getCoordinatesAndControls(g,f['hmtx'].metrics)
def tuples(f,g):
 c,ct=coords(f,g);result={}
 for v in f['gvar'].variations.get(g,[]):
  key=tuple(sorted((k,tuple(x)) for k,x in v.axes.items()));delta=iup_delta(v.coordinates,c,ct.endPts) if None in v.coordinates else v.coordinates
  x=result.setdefault(key,[(0,0)]*len(c));assert len(delta)==len(c);result[key]=[(a+u,b+v) for (a,b),(u,v) in zip(x,delta)]
 return result
def sig(f,g):
 x=f['glyf'][g];c,ct=coords(f,g)
 if x.isComposite():s=('c',tuple((p.glyphName,p.x,p.y,getattr(p,'transform',None),p.flags) for p in x.components))
 elif x.numberOfContours:s=('s',tuple(map(tuple,x.coordinates)),tuple(x.endPtsOfContours),tuple(x.flags),x.program.getBytecode())
 else:s=('e',)
 return s,tuple(map(tuple,c)),tuple(sorted((k,tuple(v)) for k,v in tuples(f,g).items())),f['hmtx'].metrics[g]
def glif(blob):
 r=ET.fromstring(blob);o=r.find('outline');assert len(o)==2
 return [(otRound(float(p.get('x'))),otRound(float(p.get('y')))) for c in o for p in c],[len(c) for c in o],r.find('advance').attrib
def reverse(font,g,selected):
 x=font['glyf'][g];assert not x.isComposite() and not x.program.getBytecode();perm=[];start=0
 for k,end in enumerate(x.endPtsOfContours):
  perm.extend([start]+list(range(end,start,-1)) if k in selected else list(range(start,end+1)));start=end+1
 co,ct=coords(font,g);p=perm+list(range(len(perm),len(co)));tu=tuples(font,g);n=copy.deepcopy(x);n.coordinates=GlyphCoordinates([x.coordinates[i] for i in perm]);n.flags=array.array('B',[x.flags[i] for i in perm])
 return n,[TupleVariation(dict(k),[v[i] for i in p]) for k,v in sorted(tu.items())]
def chunks(f):
 l=list(f['loca'].locations);b=f.reader['glyf'];return {g:b[l[i]:l[i+1]] for i,g in enumerate(f.getGlyphOrder())}
def writer(old,dst,tables):
 with dst.open('wb') as h:
  tags=list(old.reader.keys());w=SFNTWriter(h,len(tags),sfntVersion=old.sfntVersion)
  for t in tags:w[t]=tables[t] if t in tables else old.reader[t]
  w.close()
def new_tables(f,chunks):
 loc=[0]
 for k in f.getGlyphOrder():loc.append(loc[-1]+len(chunks[k]))
 f['loca'].set(loc);assert f['head'].indexToLocFormat==1
 return {'glyf':b''.join(chunks[k] for k in f.getGlyphOrder()),'loca':f['loca'].compile(f),'gvar':f['gvar'].compile(f)}
try:
 stage=base/'finishing-stage';integrated=P((stage/'flatprod-jobdir').read_text().strip())/'Rebased-Isolated'
 lr=J(W/R['localized_receipt']);lp=J(W/R['localized_recipe']);dp=J(W/R['dong_plan'])
 with zipfile.ZipFile(W/R['counter_overlay']) as z:
  src=json.loads(z.read('Trial-Source-Receipt.json'))
  for s,v in R['slopes'].items():
   n=v['name'];bp=base/'Raw-Inputs'/n;np=C/'new/Raw-Inputs'/n;mp=base/'Metric-Only'/n;ip=integrated/n
   assert H(bp)==lr['slopes'][s]['base_raw_sha256'] and H(np)==v['actual_source_raw_sha256'] and H(mp)==v['metric_sha256'] and H(ip)==v['integrated_sha256']
   A=TTFont(bp);T=TTFont(np);L=TTFont(bp,recalcTimestamp=False,recalcBBoxes=False);co,ct=coords(A,g);outer=A['glyf'][g].endPtsOfContours[0]+1;count=len(co)-4
   default=f'Sources/OrnithP2-{s}-400.ufo/glyphs/uni00F_0.glif';pp,pc,pa=glif(read_base(default));assert list(map(tuple,co[:count]))==pp and pc[0]==outer
   rows=[x for x in src['records'] if x['slope']==s];knots=[0.0]+[floatToFixedToFloat((float(x['master'].replace('p','.'))-400)/500,14) for x in rows]+[lp['positive_support_end']]
   assert knots==sorted(set(knots));nterms=0;q=rec['slopes'][s]={'source_raw_sha256':H(np),'base_raw_sha256':H(bp),'base_metric_sha256':H(mp)};save()
   for i,row in enumerate(rows,1):
    path=row['path'];old=z.read('before/'+path);new=z.read('overlay/'+path);assert old==read_base(path) and B(old)==row['before_sha256'] and B(new)==row['after_sha256']
    bo,bc,ba=glif(old);to,tc,ta=glif(new);assert len(bo)==len(to)==count and bc==tc==pc and ba==ta
    delta=[(x2-x1,y2-y1) for (x1,y1),(x2,y2) in zip(bo,to)]+[(0,0)]*4;assert all(x==(0,0) for x in delta[:outer]) and any(x!=(0,0) for x in delta[outer:count])
    support={'wght':(knots[i-1],knots[i],knots[i+1])};assert 0<=support['wght'][0]<support['wght'][1]<support['wght'][2]<0.4
    L['gvar'].variations[g].append(TupleVariation(support,delta));nterms+=1
   loc=O/'Localized'/n;L.save(loc);L.close();q['localized_sha256']=H(loc);q['source_derived_local_supports']=nterms;save();assert q['localized_sha256']==lr['slopes'][s]['localized_raw_sha256']
   L=TTFont(loc);c0,_=coords(T,g);cl,_=coords(L,g);no=T['glyf'][g].endPtsOfContours[0]+1;ol=L['glyf'][g].endPtsOfContours[0]+1
   assert T.getGlyphOrder()==A.getGlyphOrder() and T.getBestCmap()==A.getBestCmap() and list(map(tuple,c0[no:]))==list(map(tuple,cl[ol:]))
   tu=tuples(T,g);lu=tuples(L,g);combined={}
   for k in sorted(set(tu)|set(lu)):
    delta=list(tu.get(k,[(0,0)]*len(c0))[:no])+list(lu.get(k,[(0,0)]*len(cl))[ol:]);assert len(delta)==len(c0)
    if any(x!=(0,0) for x in delta):combined[k]=delta
   N=TTFont(np,recalcTimestamp=False,recalcBBoxes=False);N['gvar'].variations[g]=[TupleVariation(dict(k),val) for k,val in combined.items()]
   rp=O/'Rebound'/n;N.save(rp);N.close();q['rebound_sha256']=H(rp);save();assert q['rebound_sha256']==v['actual_source_counter_rebound_sha256'];N=TTFont(rp)
   M=TTFont(mp,recalcTimestamp=False,recalcBBoxes=False);F=TTFont(mp,recalcTimestamp=False,recalcBBoxes=False);I=TTFont(ip,recalcTimestamp=False,recalcBBoxes=False)
   assert M.getGlyphID(g)==N.getGlyphID(g)==147 and M.getBestCmap()==I.getBestCmap() and M.getGlyphOrder()==I.getGlyphOrder()
   assert not any(M['glyf'][k].isComposite() and any(x.glyphName in (g,d) for x in M['glyf'][k].components) for k in M.getGlyphOrder())
   assert N['hmtx'][g]==M['hmtx'][g] and list(map(tuple,coords(N,g)[0][-4:]))==list(map(tuple,coords(M,g)[0][-4:]))
   # Original reviewed bridge expanded every glyph before replacing eth.
   oldsig={name:sig(F,name) for name in F.getGlyphOrder()}
   F['glyf'][g],F['gvar'].variations[g]=reverse(N,g,[0,1])
   want=sig(F,g)
   ep=O/'Eth'/n;F.save(ep,reorderTables=False);F.close();q['eth_sha256']=H(ep);save();assert q['eth_sha256']==v['approved_eth_sha256'];F=TTFont(ep)
   assert sig(F,g)==want and [name for name in F.getGlyphOrder() if sig(F,name)!=oldsig[name]]==[g]
   p=dp['slopes'][s]['permutation_including_phantoms'];assert p[:256]==list(range(256)) and p[256:280]==[256]+list(range(279,256,-1)) and p[-4:]==list(range(280,284))
   D=TTFont(ip,recalcBBoxes=False,recalcTimestamp=False);t=copy.deepcopy(I['glyf'][d]);assert t.endPtsOfContours==[127,255,279] and not t.program.getBytecode()
   t.coordinates=GlyphCoordinates([t.coordinates[i] for i in p[:-4]]);t.flags=array.array('B',[t.flags[i] for i in p[:-4]]);D['glyf'].glyphs[d]=t;D['gvar'].variations[d]=[TupleVariation(dict(x.axes),[x.coordinates[i] for i in p]) for x in I['gvar'].variations[d]]
   ch=chunks(I);payload=D['glyf'][d].compile(D['glyf'],recalcBBoxes=False);ch[d]=payload+b'\0'*((-len(payload))%4)
   hp=O/'DongHistorical'/n;writer(I,hp,new_tables(D,ch));q['historical_dong_sha256']=H(hp);save();assert q['historical_dong_sha256']==v['dong_historical_sha256'];Q=TTFont(hp)
   dp2=O/'Dong'/n;writer(M,dp2,{k:Q.reader[k] for k in ('glyf','loca','gvar')});q['dong_sha256']=H(dp2);save();assert q['dong_sha256']==v['approved_dong_sha256'];D=TTFont(dp2)
   C2=TTFont(mp,recalcBBoxes=False,recalcTimestamp=False);allch=chunks(M);allch[g]=chunks(F)[g];allch[d]=chunks(D)[d];C2['gvar'].variations[g]=copy.deepcopy(F['gvar'].variations[g]);C2['gvar'].variations[d]=copy.deepcopy(D['gvar'].variations[d])
   dest=O/'Combined'/n;writer(M,dest,new_tables(C2,allch));q['combined_sha256']=H(dest);save();assert q['combined_sha256']==R['combined_expected_hashes'][s],(s,q['combined_sha256'])
   G=TTFont(dest);changed=[k for k in M.getGlyphOrder() if sig(M,k)!=sig(G,k)];tables=sorted(k for k in M.reader.keys() if M.reader[k]!=G.reader[k])
   assert set(changed)=={g,d} and sig(G,g)==sig(F,g) and sig(G,d)==sig(D,d) and tables==['glyf','gvar','head','loca']
   assert G.getBestCmap()==M.getBestCmap() and G.getGlyphOrder()==M.getGlyphOrder() and chunks(G)==allch
   q.update(changed_glyphs=changed,changed_tables=tables,unrelated_glyphs_exact=len(M.getGlyphOrder())-2,glyphs=len(G.getGlyphOrder()),encoded=len(G.getBestCmap()),exact_previously_reviewed_final=True);save();print('PASS',s,q['combined_sha256'],flush=True)
 assert tree(candidate_src)==cur and tree(S)==parent
 rec.update(status='PASS_HOSTED_COMBINED_SOURCE_ONLY_REPLAY_BYTE_EXACT_BOTH_SLOPES',temporary_combined_dir=str(O/'Combined'),previous_shaping_renderer_focused_checker_evidence_retained_by_exact_byte_identity=True,source_tree_sha256=seal(cur),source_count=len(cur),all_ten_source_generated_comparator_roles_verified=True,parent_source_unchanged=True);save();print(json.dumps(rec,indent=2));print('PRIVATE HOSTED COMBINED SOURCE ONLY EXACT FINAL HASHES PASS; no promotion or release',flush=True)
except BaseException as err:
 rec.update(status='HOLD_COMBINED_SOURCE_ONLY_REPLAY_FAILED',error=repr(err));save();raise
