// Standalone check with no DOM packages. Run with node check.cjs.
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const assert=require("node:assert/strict");
const get=s=>fs.readFileSync(path.join(__dirname,s),"utf8");
const doc=get("index.html"), C=Object.create(null);
for (const [,id] of doc.matchAll(/ id="([^"]+)"/g)) {
  assert.ok(!(id in C));
  C[id]={clientWidth:300,setAttribute(k,v){this[k]=v},insertAdjacentHTML(_,s){this.innerHTML+=s}};
}
C.method.value="chebyshev";
const context=vm.createContext({document:{getElementById:id=>C[id]},window:{addEventListener(){}}});
vm.runInContext(doc.split("<script>")[1].split("</script>")[0],context);
assert.equal(C.slots.textContent,"1, 3, 31");
const archive=JSON.parse(get("../../../artifacts/campaign61/diagonal_pi.json")).tables;
for(const n of [2,4,8,16,32,64,128,256]){
  C.depth.value=n;
  for(const name of ["direct","euler","centred","chebyshev"]){
    C.method.value=name;
    C.method.onchange();
    assert.equal(C.error.textContent,Number(archive[n][name].error).toExponential(3).replace("e-","e−"));
    assert.doesNotMatch(C.pmf.innerHTML,/NaN|undefined|Infinity/);
    const weights=context.weights(n,name);
    assert.ok(Math.abs(1-weights.reduce((x,y)=>x+y))<1e-12);
    const [a,b=1]=archive[n][name].gain.split("/").map(Number);
    assert.ok(Math.abs(a/b-weights.reduce((x,y,i)=>x+i*y,0))<1e-10);
  }
}
for(const {n,range} of JSON.parse(get("../../../artifacts/campaign61/diagonal_skip.json"))){
  C.menu.value=n+1;
  C.menu.onchange();
  assert.equal(C.slots.textContent,"1, 3, "+(2*n+1));
  assert.ok(Math.abs(context.solve(n,0).min-range[0])<1e-12);
  for(const w of [0,5000,10000]){
    C.noise.value=w; C.noise.oninput();
    assert.doesNotMatch(C.curve.innerHTML,/NaN|undefined|Infinity/);
    const {q:[a,b,c],x,delta,cost}=context.solve(n,w/10000);
    const error=t=>1-(1+t)*(a+b*t+c*t**n);
    assert.ok(Math.abs(error(0)+error(x))<1e-13);
    assert.ok(Math.abs(error(0)-error(1))<1e-13);
    assert.ok(cost<=(1+24*delta)/17+1e-13);
  }
  assert.equal(C.slots.textContent,"1, 3");
}
console.log("32 depth distributions and 11 height menus passed");
