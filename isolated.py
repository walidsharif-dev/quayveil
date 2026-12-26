"""Separate E-only functional test on development cases, outside the primary test."""
import json
from pathlib import Path
import numpy as np
from quayveil.learn import probability,decide
from quayveil.run import encoder
from quayveil.secure import Client
from quayveil.yard import generate
if __name__=='__main__':
    model=json.loads(Path('artifacts/model.json').read_text())
    _,x=generate('pilot')
    w,b=model['params'][-2:]
    with Client(w,b[0]) as client:
        for item in x[:20]:
            emb=encoder(item[None],model)
            value,_=client.call(emb,'E')
            clear=emb@np.asarray(w)+b[0]
            assert abs(value-clear)<1e-3
            assert decide(probability(clear,model),model['threshold'])==decide(probability(value,model),model['threshold'])
        print('Pilot-only E path passed 20/20 within 0.001 logit tolerance. No readable embedding sent to this worker.')
