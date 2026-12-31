"use strict";

const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const {runInNewContext}=require("node:vm");
const {test}=require("node:test");
const page=readFileSync(join(__dirname,"holes.html"),"utf8");
const scripts=Object.fromEntries([...page.matchAll(/<script id="([^"]+)"[^>]*>([\s\S]*?)<\/script>/g)].map(m=>[m[1],m[2]]));
const engine=runInNewContext(scripts["walk-math"]+"\n;Walks");
const data=JSON.parse(scripts.charts);

test("the full table matches the archive and every tour uses surviving edges",()=>{
  const text=readFileSync(join(__dirname,"../../../artifacts/campaign60/people.json"),"utf8");
  assert.equal(scripts.charts,"\n"+text);
  const links=new Set(data.edges.map(row=>row.join()));
  for(const plan of Object.values(data.panels)){
    for(const p of plan.paths) p.forEach((v,j)=>{
      assert(!plan.deleted.includes(v));
      const w=p[(j+1)%p.length];
      assert(links.has([Math.min(v,w),Math.max(v,w)].join()));
    });
  }
});
test("every single erasure decodes and both populations fit after each double loss",()=>{
  for(const [key,plan] of Object.entries(data.panels)) for(const num of [2,3]){
    const n=plan.paths.length, bits=0x235f&((1<<(n-1))-1);
    const m=engine.measure(data,key,num,bits);
    const zero=engine.measure(data,key,num,0);
    assert.deepEqual(m.old,zero.old);
    assert.equal(m.answers.reduce((x,y)=>x^y,0),m.rhs);
    if(num===3) assert(!m.old.slice(0,m.edges).some(Boolean));
    for(let i=0;i<n;i++){
      const values=m.answers.slice(); values[i]=null;
      assert.equal(engine.solve(values,m.rhs).known,m.answers[i]);
      for(let j=0;j<i;j++){
        const newer=engine.twin(bits,[i,j],n);
        const other=engine.measure(data,key,num,newer);
        assert.equal(engine.twin(newer,[i,j],n),bits);
        assert.deepEqual(m.old,other.old);
        m.answers.forEach((v,k)=>assert.equal(v^other.answers[k],Number(i===k||j===k)));
        const shown=values.slice(); shown[j]=null;
        assert.equal(engine.solve(shown,m.rhs).possibilities,2);
      }
    }
  }
});

test("view controls reach the twin and return to the original display",()=>{
  const items={};
  function el(){
    return {children:[],dataset:{},setAttribute(k,v){this[k]=String(v)},
      addEventListener(k,f){this["on"+k]=f},classList:{toggle(){}},
      replaceChildren(){this.children=[]},appendChild(o){this.children.push(o)}};
  }
  const cases=["one","near","apart","touch"].map(key=>({...el(),dataset:{key}}));
  const document={getElementById(id){return items[id]??=el()},querySelectorAll(){return cases},createElement:el};
  document.getElementById("charts").textContent=scripts.charts;
  runInNewContext(scripts["walk-math"]+"\n"+scripts["walk-view"],{document});
  for(const b of cases){
    b.onclick();
    const raw=items.route.innerHTML;
    items.another.onclick();items.another.onclick();
    assert.equal(items.twin.disabled,false);
    const before=items.readings.children.map(b=>b.innerHTML);
    items.twin.onclick();
    assert.deepEqual(items.readings.children.map(b=>b.innerHTML),before);
    assert.equal(items.changed.textContent,0);
    items.reset.onclick();assert.equal(items.route.innerHTML,raw);
    items.population.value="2"; items.population.onchange();
    items.readings.children[2].onclick();assert.match(items.verdict.textContent,/recoverable/);
    items.next.onclick();items.prev.onclick();
  }
});
