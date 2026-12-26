// Local model only. Reproduce the two residual temporal blocks in Float64.
function predict(history,speed) {
 const {mu,sd,params:p,cal,threshold}=model;
 const affine=(x,W,b,res)=>b.map((base,j)=>Math.tanh(x.reduce((z,v,i)=>z+v*W[i][j],0)+base+(res?res[j]:0)));
 const z=history.map(row=>row.map((v,j)=>((j===4?speed:v)-mu[j])/sd[j]));
 const h=z.map(row=>affine(row,p[0],p[1]));
 const blank=Array(16).fill(0);
 const u=h.map((row,i)=>affine(row.concat(h[i-1]||blank,h[i-2]||blank),p[2],p[3],row));
 const e=affine(u[7].concat(u[5],u[3]),p[4],p[5],u[7]);
 const s=e.reduce((total,v,i)=>total+v*p[6][i],0)+p[7][0];
 const prob=1/(1+Math.exp(-cal[0]*s-cal[1]));
 return {prob,warn:prob>=threshold};
}
