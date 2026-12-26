"""Local client with a fixed evaluator in a fresh interpreter. No network endpoint."""
import multiprocessing as mp
import os, time
import numpy as np
import tenseal as ts

def clock(): return time.perf_counter_ns()/1e6

def evaluator(pipe,public,w,b):
    ctx=ts.context_from(public,n_threads=1)
    assert ctx.is_public() and not ctx.has_secret_key()
    pipe.send((os.getpid(),ctx.has_secret_key()))
    while True:
        job=pipe.recv()
        if job is None: break
        typ,req=job
        t=clock()
        if typ=='E':
            v=ts.ckks_vector_from(ctx,req)
            a=clock()
            result=v.dot(w)+b
            z=clock()
            msg=result.serialize()
        else:
            v=np.frombuffer(req,dtype='<f8')
            a=clock()
            result=np.dot(v,w)+b
            z=clock()
            msg=np.asarray([result],dtype='<f8').tobytes()
        pipe.send((msg,a-t,z-a,clock()-z))
    pipe.close()

class Client:
    def __init__(self,w,b):
        start=clock()
        self.ctx=ts.context(ts.SCHEME_TYPE.CKKS,poly_modulus_degree=8192,
             coeff_mod_bit_sizes=[60,40,40,60],n_threads=1)
        self.ctx.global_scale=2**40
        self.ctx.generate_galois_keys()
        public=self.ctx.serialize(save_secret_key=False,save_relin_keys=False)
        pool=mp.get_context('spawn')
        self.pipe,other=pool.Pipe()
        self.worker=pool.Process(target=evaluator,args=(other,public,list(map(float,w)),float(b)),daemon=True)
        self.worker.start()
        other.close()
        pid,sk=self.receive()
        assert not sk and pid!=os.getpid()
        self.setup={'setup_ms':clock()-start,'public_bytes':len(public),'separate_process':True,'server_has_secret':sk}
    def receive(self):
        if not self.pipe.poll(60): raise TimeoutError('evaluation timeout')
        return self.pipe.recv()
    def call(self,x,arm='E'):
        t=clock()
        v=ts.ckks_vector(self.ctx,x.tolist()) if arm=='E' else x
        a=clock()
        req=v.serialize() if arm=='E' else np.asarray(v,dtype='<f8').tobytes()
        b=clock()
        self.pipe.send((arm,req))
        msg,des,ev,ser=self.receive()
        c=clock()
        result=ts.ckks_vector_from(self.ctx,msg) if arm=='E' else np.frombuffer(msg,dtype='<f8')
        d=clock()
        val=result.decrypt()[0] if arm=='E' else float(result[0])
        e=clock()
        return val,dict(encrypt_ms=a-t,serial_ms=b-a+ser,deserial_ms=des+d-c,
            eval_ms=ev,decrypt_ms=e-d,ipc_ms=c-b-des-ev-ser,request_B=len(req),reply_B=len(msg),compute_ms=e-t)
    def close(self):
        self.pipe.send(None)
        self.worker.join(15)
        self.pipe.close()
        assert self.worker.exitcode==0
    def __enter__(self): return self
    def __exit__(self,*_): self.close()

def check():
    # Standard vector dot-product fixture with known clear result.
    w=np.arange(1,17)/16
    v=np.linspace(-1,1,16)
    with Client(w,.375) as client:
        print(client.setup)
        for arm in 'DEEE':
            value,stats=client.call(v,arm)
            assert abs(value-(v@w+.375))<1e-3
            print(arm,'passed',stats)
if __name__=='__main__': check()
