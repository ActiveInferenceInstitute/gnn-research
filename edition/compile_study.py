"""Author a self-contained paired study from a reviewed component and the installed Core reader."""
import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

from gnn.model_record import read_model


def write(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False,sort_keys=True)+'\n')

def compile_study(root,key):
    sys.path[0:0]=[str(root),str(root/'vendor')]
    study=root/'studies'/key
    settings=root/'settings'
    settings.mkdir(exist_ok=True)
    op=study/'operators.py'
    module_spec=importlib.util.spec_from_file_location('operators',op)
    module=importlib.util.module_from_spec(module_spec)
    sys.modules['operators']=module
    module_spec.loader.exec_module(module)
    spec=module.SPEC
    latent,obs,act=(spec[n] for n in ('latent','observation','action'))
    src=study/'model.gnn.md'
    rec=study/'model.record.json'
    params='\n'.join(f'{k}={v}' for k,v in spec['parameters'].items())
    src.write_text(f"""# {spec['name']}

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
{spec['name']}

## ModelAnnotation
{spec['question']} {spec['mechanism']} Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
{latent}[1,type=float]
{obs}[1,type=float]
{act}[1,type=float]
outcome[1,type=float]

## Connections
{latent}>{obs}
{obs}>{act}
{act}>outcome
{latent}>outcome

## InitialParameterization
{params}

## Equations
{obs}=observe({latent})
{act}=decide({obs})
outcome=score({latent},{act})

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
{latent}=HiddenState
{obs}=Observation
{act}=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
""")
    record=read_model(src)
    if not record['compliant'] or not record['gnn']['commit']:
        raise ValueError((src,record['gnn'],record['compliance'],record['typecheck']))
    write(rec,record)
    config=settings/(key+'.json')
    write(config,spec['settings'])
    def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
    meta=json.loads((root/'domain.json').read_bytes())
    identity=meta['id']+'.'+key
    binding=dict(schema='gnn-study/v1',key=key,id=identity,reader=record['gnn'],files={k:sha(p) for k,p in dict(model=src,record=rec,settings=config,operator=op).items()})
    write(study/'binding.json',binding)
    write(study/'design.json',spec)
    print(identity,record['typecheck']['valid'],record['model']['ontology'],flush=True)

if __name__=='__main__':
    parse=argparse.ArgumentParser(description=__doc__)
    parse.add_argument('root',type=Path)
    opts=parse.parse_args()
    for key in ('primary','second'):
        compile_study(opts.root.resolve(),key)
