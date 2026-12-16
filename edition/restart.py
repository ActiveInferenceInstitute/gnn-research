#!/usr/bin/env python3
"""Verify an offline release and optionally restore, sample or reproduce all studies."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ENV=dict(os.environ,GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM='1',GIT_ALLOW_PROTOCOL='file',GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0',
         UV_OFFLINE='1',PYTHONDONTWRITEBYTECODE='1',LEAN_NUM_THREADS='2',
         OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')

def require(ok,msg):
    if not ok:raise ValueError(str(msg))
def sha(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def command(d,*args,py=None):
    result=subprocess.run(args,cwd=d,env=ENV if py is None else ENV|{'PYTHON':py},stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=2400)
    output=result.stdout+'\n'+result.stderr
    if result.returncode:raise RuntimeError(f'{d.name} {args[:3]} failed\n'+output[-1200:])
    return result.stdout.strip() if not py else output

def inventory():
    seen=set()
    for line in (HERE/'SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1)
        p=HERE/name
        require(name not in seen and not p.is_symlink() and p.resolve().is_relative_to(HERE) and p.is_file() and sha(p)==h,'changed or unsafe '+name)
        seen.add(name)
    require({'restart.py','manifest.json','README.md','START-HERE.html','Program/Methods.pdf','Program/Proofs/checked.json'}<=seen,'incomplete inventory')
    plan=read(HERE/'manifest.json')
    require(plan['edition']==9,'release edition')
    records=plan['repositories']
    require(len(records)==len(set(r['repository'] for r in records))==len(set(r['doi'] for r in records))==12,'duplicate paper')
    require([r['id'] for r in records]==['H','B']+[f'{n:02}' for n in range(1,11)],'assignment roster')
    proofs=read(HERE/'Program/Proofs/checked.json')
    require(len(proofs['proofs'])==len(set(proofs['proofs']))==116,'proof inventory')
    for r in records:
        name=r['repository']
        require(re.fullmatch('gnn-[a-z0-9-]+',name),'unsafe slug')
        for x in ['baseline','commit','main','tree']:
            require(re.fullmatch('[a-f0-9]{40}',r[x]),x)
        d=HERE/'Studies'/name
        for ext in ['.pdf','.html','.bundle']:
            f=d/(name+ext)
            require(str(f.relative_to(HERE)) in seen and sha(f)==r['files'][ext],str(f))
        check=read(d/'verification.json')
        require(check['commit']==r['commit'] and check['pdf_sha256']==r['files']['.pdf'] and check['offline_sha256']==r['files']['.html'] and check['reserved_doi']==r['doi'],'paper identity')
        for item in proofs['modules']:
            if item.get('repo')==name:require(item['commit']==r['commit'],'proof identity')
    print('Verified',len(seen),'files and 12 papers.',flush=True)
    return records

def validate(d,row):
    def git(*args):return command(d,'git',*args)
    require(d.is_dir() and not d.is_symlink() and (d/'.git').is_dir(),'unsafe checkout '+str(d))
    require(git('rev-parse','HEAD')==row['commit'] and git('rev-parse','HEAD^{tree}')==row['tree'] and git('branch','--show-current')==row['branch'] and git('rev-parse','main')==row['main'],'unexpected checkout '+str(d))
    require(not git('remote') and not git('status','--porcelain','--untracked-files=all'),'modified checkout or remote '+str(d))
    git('fsck','--full','--strict')
    git('merge-base','--is-ancestor',row['baseline'],'HEAD')
    git('diff','--exit-code',row['baseline'],'HEAD','--','evidence/pilot.json','evidence/robustness.json','scripts/generative.py','evidence/trials.jsonl','evidence/evaluator.jsonl')
    if row['studies']:
        ident=read(d/'domain.json')
        receipt=read(d/'tests/expected.json')
        require(ident['id']==row['id'] and ident['repository']==row['repository'] and receipt['case']==row['case'] and receipt['repository']==row['historical'],'reference identity')
        git('diff','--exit-code',row['baseline'],'HEAD','--','tests/expected.json','models/reference.gnn.md')
        for key in row['studies']:
            require(sha(d/'evidence'/('validation-'+key+'.json'))==row['validation'][key],'validation '+key)
            study=d/'studies'/key
            draw=read(study/'draw.json')
            require(draw['frozen']==sha(study/'freeze.json'),'protocol drift')
            registered=draw['registration_commit']
            require(re.fullmatch('[a-f0-9]{40}',registered),'registration ID')
            git('merge-base','--is-ancestor',registered,'HEAD')
            git('diff','--exit-code',registered,'HEAD','--','studies/'+key+'/validation.py','studies/'+key+'/validation.md','studies/'+key+'/freeze.json')
            require(not git('ls-tree',registered,'--','studies/'+key+'/draw.json'),'premature disclosure')
            require(sha(d/'evidence'/(key+'.json'))==row['receipts'][key],'binding '+key)
    require(read(d/'docs/manuscript/reservation.json')['doi']==row['doi'],'reservation identity')

def restore(root,records):
    require(not root.is_symlink(),'refuse symlink destination')
    if root.exists():
        require(root.is_dir() and {p.name for p in root.iterdir()}=={r['repository'] for r in records},'reuse only an exact clean restoration')
        for r in records:validate(root/r['repository'],r)
        print('Clean restoration reused.',flush=True)
        return
    root.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.domain-',dir=root.parent) as tmp:
        stage=Path(tmp)/'repos';stage.mkdir()
        for row in records:
            name=row['repository']
            bundle=HERE/'Studies'/name/(name+'.bundle')
            d=stage/name;d.mkdir()
            command(d,'git','init','-q','-b','unborn')
            command(d,'git','bundle','verify',bundle)
            command(d,'git','fetch','--quiet',bundle,'refs/heads/*:refs/heads/*')
            command(d,'git','switch','--quiet',row['branch'])
            validate(d,row)
        require(not root.exists(),'destination appeared')
        stage.rename(root)
    print('Restored twelve repositories without remotes.',flush=True)

def seed17(d,r,python):
    # The verifier reports elapsed times separately. Keep every scientific field.
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)
        command(d,python,'experiment.py','--config','fixtures/small.json','--seed','17','--output',out/'run-17.json')
        files={f.relative_to(out).as_posix() for f in out.rglob('*') if f.is_file()}
        require(files==r['seed17'].keys(),'replay roster '+d.name)
        for name in files:
            f=out/name; h=sha(f)
            if 'lean_packet' in r['capabilities'] and name=='run-17.json':
                data=read(f)
                for t in data['execution']['timings']:
                    for field in ('call_wall_ms','pre_action_wall_ms'):
                        values=t[field]
                        require(all(type(x) in (float,int) and math.isfinite(x) and x>=0 for x in values),'invalid timing')
                        t[field]=[None]*len(values)
                h=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            require(h==r['seed17'][name],'scientific replay '+d.name+' '+name)

def evaluate(root,records,python,full):
    def run(r):
        d=root/r['repository']
        if not full:
            command(d,'sh','run.sh','quick',py=python)
            if r['studies']:command(d,'sh','run.sh','validate','--all','--quick',py=python)
            return dict(name=d.name,quick=True)
        output=command(d,'sh','run.sh','evidence',py=python)
        count=re.search(r'Ran (\d+) tests?',output)
        require(count and '\nOK' in output and 'skipped=' not in output and 'expected failures=' not in output,'test inventory '+d.name)
        output=output.replace("... Verified semantic and numerical controls\nok","... ok")
        tests=re.findall(r'^test\w+ \(([^)\n]+)\) \.\.\. ok$',output,re.M)
        require(len(tests)==int(count[1]) and len(tests)>=r['minimum_tests'],'incomplete tests '+d.name)
        command(d,python,'scripts/number_equations.py','--check')
        command(d,'uv','lock','--check','--offline','--python',python) if shutil.which('uv') else None
        if r['studies']:
            for script in ('bind.py','scripts/verify_model.py'):
                command(d,python,'-I',script,HERE/'Program/Reader')
            for k in r['studies']:command(d,'sh','run.sh','study','verify',k,py=python)
            for k in r['studies']:command(d,'sh','run.sh','inference',k,'--check',py=python)
            command(d,'sh','run.sh','validate','--all',py=python)
            seed17(d,r,python)
        validate(d,r)
        print(d.name,len(tests),'passed',flush=True)
        return dict(name=d.name,commit=r['commit'],tests=tests)
    with ThreadPoolExecutor(max_workers=2) as pool:totals=list(pool.map(run,records))
    print(command(root,python,'-B',HERE/'Program/validate.py',root,'--diagnostics'),flush=True)
    bench=root/'gnn-benchmarks';hub=root/'gnn-research'
    require((bench/'registry-v2.json').read_bytes()==(hub/'registry-v2.json').read_bytes(),'registry drift')
    paired=json.loads(command(bench,python,'paired.py',root))
    require(paired['studies_checked']==20 and paired==read(HERE/'Program/Verification/paired.json'),'paired evaluation')
    controls=json.loads(command(bench,python,'scripts/independent_v2.py',root))
    require(len(controls)==29 and controls==read(HERE/'Program/Verification/microcases.json'),'control drift')
    command(hub,python,'dispatch.py','--siblings',root)
    with tempfile.TemporaryDirectory() as tmp:
        receipts=Path(tmp)/'receipts';receipts.mkdir()
        report=Path(tmp)/'report.json'
        for r in records:
            if r['studies']:
                raw=command(root/r['repository'],python,'reference.py')
                (receipts/(r['historical']+'.json')).write_text(raw+'\n')
        command(bench,python,'benchmark.py','--siblings',root,'--receipts',receipts,'--report',report)
        check=json.loads(command(hub,python,'dispatch.py','--check-receipts',receipts,'--benchmark-report',report,'--benchmark-revision',command(bench,'git','rev-parse','HEAD'),'--benchmark-report-sha256',sha(report)))
        require(check['complete'] and check['counts']['externally_verified']==10,'v1 audit')
    print('Confirmed 10 original controls, 29 independent microcases and 20 study ledgers.',flush=True)
    return totals

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--restore',type=Path)
    p.add_argument('--python',default=sys.executable)
    p.add_argument('--report',type=Path)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--quick',action='store_true')
    mode.add_argument('--test',action='store_true')
    args=p.parse_args()
    if (args.quick or args.test) and not args.restore:p.error('supply --restore for a replay')
    records=inventory()
    if args.restore:
        root=args.restore.absolute()
        restore(root,records)
        if args.quick or args.test:
            version=command(root,args.python,'-c','import platform; print(platform.python_version())')
            require(version.startswith(('3.14.','3.15.')),'use Python 3.14 or 3.15')
            results=evaluate(root,records,args.python,args.test)
            if args.report:
                with args.report.open('x') as f:json.dump(dict(python=version,full=args.test,results=results),f,indent=2)
            if args.test:print(sum(len(x['tests']) for x in results),'tests passed on',version)
if __name__=='__main__':main()
