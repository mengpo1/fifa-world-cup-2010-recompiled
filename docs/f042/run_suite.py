#!/usr/bin/env python3
"""Runs the unit tests of a build tree many times, each time in a newly shuffled order.

ctest numbers the discovered tests in the order `unit_tests --list-tests` gave them, which Catch2
draws at random at build time, and starts them in that order; the cost data of an earlier run
would change it, so it is removed. One iteration stands for the test phase of one new build.

    [SEED=N] run_suite.py BUILD_TREE RUNS JOBS LABEL OUT.json [ctest argument ...]
"""
import atexit,subprocess,sys,time,os,re,random,json,shutil,glob,collections,tempfile
tree,runs,jobs,label,out=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4],sys.argv[5]
extra=sys.argv[6:]
d=f'{tree}/tests/unit'
gen=[f for f in glob.glob(d+'/unit_tests*_tests.cmake')]
assert len(gen)==1,gen
gen=gen[0]
text=open(gen).read()
atexit.register(lambda: open(gen,'w').write(text))
parts=re.split(r'(?m)^(?=add_test\()',text)
head,blocks=parts[0],parts[1:]
m=re.search(r'(?m)^set\( ',blocks[-1]) or re.search(r'(?m)^set\(',blocks[-1])
tail=blocks[-1][m.start():] if m else ''
if m: blocks[-1]=blocks[-1][:m.start()]
rng=random.Random(int(os.environ.get('SEED','1')))
S=re.compile(r'^\s*Start\s+(\d+): (.*?)\s*$');E=re.compile(r'^\s*\d+/(\d+) Test\s+#(\d+): (.*?) \.*\s*(\*\*\*)?(Passed|Failed|Skipped|Timeout|Exception)')
KNOWN={'unit.Depfile escapes characters make treats as syntax','unit.from_sys then to_sys round-trips for whole-second values','unit.calendar recomposition: decompose then recompose round-trips','unit.calendar decomposition: NT epoch (1601-01-01)','unit.calendar recomposition: known dates produce correct FILETIMEs'}
fails=collections.Counter();over=0;overv=0;bad=0;res=[];t00=time.time()
for i in range(runs):
    rng.shuffle(blocks); open(gen,'w').write(head+''.join(blocks)+tail)
    shutil.rmtree(tree+'/Testing',ignore_errors=True)
    tmp=tempfile.mkdtemp(prefix='f042run',dir='/tmp')
    env=dict(os.environ,TMPDIR=tmp,HOME=tmp,XDG_RUNTIME_DIR=tmp)
    t0=time.time()
    p=subprocess.Popen(['ctest','--no-tests=error','-j',jobs,'--output-on-failure',*extra],cwd=tree,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    st={};en={}
    for l in p.stdout:
        n=time.time()
        if (x:=S.match(l)): st[int(x[1])]=(n,x[2])
        elif (x:=E.match(l)): en[int(x[2])]=(n,x[5],x[3])
    p.wait();dt=time.time()-t0
    left=os.listdir(tmp);shutil.rmtree(tmp,ignore_errors=True)
    def ov(k):
        c=[a for a in st if k in st[a][1]]
        return any(a!=b and st[a][0]<=st[b][0]<en[a][0] for a in c for b in c),len(c)
    o,nc=ov('unit.OpenExisting');v,nv=ov('unit.VFS overwrite');assert nc==5 and nv==2,(nc,nv)
    f=[en[k][2] for k in en if en[k][1] not in('Passed','Skipped') and en[k][2] not in KNOWN]
    k=[en[k][2] for k in en if en[k][1] not in('Passed','Skipped') and en[k][2] in KNOWN]
    over+=o;overv+=v;bad+=bool(f);fails.update(f)
    res.append(dict(tests=len(en),known=len(k),unexpected=f,overlap=o,overlap_vfs=v,seconds=round(dt,2),left=left))
s=dict(label=label,runs=runs,jobs=jobs,refused=bad,overlap=over,overlap_vfs=overv,unexpected=dict(fails),tests=sorted({r['tests'] for r in res}),known=sorted({r['known'] for r in res}),median_seconds=sorted(r['seconds'] for r in res)[runs//2],leftovers=sorted({x for r in res for x in r['left'] if 'rexglue' in x}))
print(json.dumps(s),flush=True)
json.dump(dict(summary=s,runs=res),open(out,'w'))
