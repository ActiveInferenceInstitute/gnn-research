"""Historical Edition 7 generator. Only for rebuilding that revision from source."""
from pathlib import Path
import json, subprocess as sp, sys, re, os
import yaml
from statistics import mean

TITLES={
'H':'What a reproducible experiment can establish about independent evidence',
'B':'Independent checks for generative models under changing observation laws',
'01':'Social evidence in honeybee nest choice and adaptive foraging',
'02':'Replication design under cohort overlap and selective disclosure',
'03':'Stale diagnostics and dependency-aware maintenance of Lean proofs',
'04':'Timing and tonal inference in changing musical ensembles',
'05':'The value of demand reports and substitution in inventory control',
'06':'Transient follow-up and population inference under selective observation',
'07':'Contact reliability and adaptive allocation in simulated ant colonies',
'08':'Experimental identification under incomplete compliance and confounding',
'09':'Transfer protection and headway regulation in stochastic transit networks',
'10':'Retrieval and temporal validity in a synthetic case-law archive'}
def number(x):
    return format(x,'.4g').replace('e-0','e-').replace('e+0','e+')
def human(s):return s.replace('_',' ')
def paper(root,row):
    if (root / "evidence/inference.json").exists():
        raise ValueError("Use the checked-in Edition 8 chapters and sh run.sh paper. This generator targets Edition 7.")
    docs=root/'docs/manuscript'
    code=row['id']
    def origin(fn):
        return sp.check_output(['git','show',row['baseline']+':docs/manuscript/'+fn],cwd=root,text=True).strip()
    def save(name,data):(docs/name).write_text(data.strip()+'\n')
    cfg=yaml.safe_load(origin('config.yaml'))
    cfg['paper']['title']=TITLES[code]
    save('config.yaml',yaml.safe_dump(cfg,sort_keys=False,allow_unicode=True,width=105))
    body=origin('04_discussion.md')
    abstract=origin('00_abstract.md')
    intro=origin('01_introduction.md')
    repro=origin('05_reproducibility.md')
    if row['studies']:
        pair=[]
        for key in row['studies']:
            study=root/'studies'/key
            model=json.loads((study/'design.json').read_bytes())
            result=json.loads((root/'evidence'/(key+'.json')).read_bytes())
            a,b=model['baseline'],model['proposal']
            role='lower' if model['direction']=='min' else 'higher'
            desc=(study/'discussion.md').read_text().strip()
            desc+='\n\n### Paired estimates\n\n'
            desc+=f'The comparator is {human(a)}. The proposed rule is {human(b)}. The score measures {model["unit"]}, with {role} scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.\n\n'
            desc+='| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |\n|:---|---:|---:|---:|---:|---:|---:|\n'
            for phase in ('development','mechanism','stress'):
                r=result['phases'][phase]['summary']
                vals=[r['n'],number(r['means'][a]['score']),number(r['means'][b]['score']),number(r['delta']),number(r['se']),r['ties']]
                desc+='| '+phase.title()+' | '+' | '.join(map(str,vals))+' |\n'
            mech=result['phases']['mechanism']['summary']
            differing=sum(x['arms'][a]['action']!=x['arms'][b]['action'] for x in result['phases']['stress']['rows'])
            v=r['delta'];se=r['se']; signed=v if role=='higher' else -v
            conclusion=('All realized scores coincide under stress.' if r['ties']==r['n'] else
                        'The stress contrast is imprecise relative to its distance from zero.' if abs(v)<=1.96*se else
                        'Under stress the mean favors the proposed rule.' if signed>0 else
                        'Under stress the mean favors the comparator.')
            desc+=f'\n{conclusion} The proposed rule improves the score in {r["favorable"]} stress worlds and worsens it in {r["adverse"]}. Stored decision records differ in {differing} worlds. The recovery measure is defined as follows. {model["recovery"].rstrip(".")}. Its stress means are {number(r["means"][a]["recovery"])} for the comparator and {number(r["means"][b]["recovery"])} for the proposal.\n\n{model["limitation"]}'
            pair.append((model,desc,mech,r))
        first,second=pair
        intro+='\n\n'+(root/'studies/synthesis.md').read_text().strip()
        body=body.replace('# Discussion','# Interpretation of the original control',1)
        body+='\n\n# Two linked experiments\n\n'
        body+='The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.\n\n'
        body+='\n\n'.join(x[1] for x in pair)
        body+='\n\n## Interpreting the contrasts\n\n'
        body+='In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.\n\n'
        body+='![Paired score improvements in the two experiments. Whiskers span 1.96 paired standard errors on either side of the mean. The horizontal scales have different units.](figures/paired.png){#fig:paired width=100% fig-alt="Development, mechanism and stress contrasts in the units of each preceding table. Positive differences favor the proposed rule."}'
        prefix=f'Two related questions motivate the simulations. {first[0]["question"]} {second[0]["question"]}'
        tail=f'In the second experiment, the proposed rule changes the mean stress score by {number(second[3]["delta"])} {second[0]["unit"]} relative to the comparator (paired standard error {number(second[3]["se"])}).'
        abstract=abstract.replace('# Abstract\n\n','# Abstract\n\n'+prefix+' ',1)+' '+tail
        insert='''## Replaying the paired studies

The GNN graph binds episode parameters and routes observations to Python decision operators. A policy can receive a packet of potential future readings. Its implementation controls access by time and action. Graph validation alone cannot establish that these release rules are followed. A separate evaluator combines decisions with the hidden world. The three scientific roles resolve through the ontology bridge. The outcome is a local evaluation field. The episode operators implement the dynamics inside these boundaries. The reference categorical filter has a narrower state space.

Run `sh run.sh full` with Python selected through the environment. The primary and second receipts distinguish original control results from new estimates. The accompanying Lean file `formal/Paired.lean` proves conditional identities for these models. Data generation and policy fidelity require independent tests.'''
        repro=repro.replace('## AI assistance',insert+'\n\n## AI assistance')
    else:
        body+='\n\n'+(root/'docs/paired.md' if code=='H' else root/'docs/paired-paper.md').read_text().strip()
        abstract+=' '+('We extend the audit to independent study identifiers, graph inputs and executable components across ten domains. A worked dependency example identifies a source of false assurance that survives exact replay.' if code=='H' else 'A second audit reconstructs paired contrasts directly from the two arms of each simulation and separates uncertainty within a setting from dependence across settings.')
    for fn,text in [('00_abstract.md',abstract),('01_introduction.md',intro),('04_discussion.md',body),('05_reproducibility.md',repro)]:save(fn,text)
    cff=yaml.safe_load((root/'CITATION.cff').read_text())
    cff.update(title=root.name+' — '+TITLES[code],version='2026.12.15.dev7',abstract=abstract.split('\n\n',1)[1])
    for key in ['url','repository-code','repository']:cff.pop(key,None)
    (root/'CITATION.cff').write_text(yaml.safe_dump(cff,allow_unicode=True,sort_keys=False))
    sp.run([sys.executable,'scripts/number_equations.py'],cwd=root,check=True)
    if row['studies']:
        sp.run([sys.executable,'-m','gnn_research.paired_plot'],cwd=root,check=True,env=dict(os.environ,PYTHONPATH='vendor:.'))
if __name__=='__main__':
    base=Path(__file__).resolve().parents[2]
    for r in json.load(open(base/'gnn-research/registry-v2.json'))['repositories']:
        if len(sys.argv)==1 or r['id'] in sys.argv[1:]:
            print(r['id'],flush=True)
            paper(base/r['repository'],r)
