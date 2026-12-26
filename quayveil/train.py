import json
from pathlib import Path
from .yard import generate,labels,trucks
from .learn import train
def get_training():
    m,x=generate('train')
    v,xv=generate('validation')
    return x,labels(m,trucks(m)),xv,labels(v,trucks(v))
if __name__=='__main__':
    net=train(*get_training())
    Path('artifacts').mkdir(exist_ok=True)
    Path('artifacts/model.json').write_text(json.dumps(net,sort_keys=True))
    print({k:v for k,v in net.items() if k not in ('mu','sd','params')})
