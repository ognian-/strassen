// From the repository root run node --test composition/context/driver/nodes.test.cjs
"use strict";
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const {runInNewContext}=require("node:vm");
const {test}=require("node:test");
const assert=require("node:assert/strict");

const html=readFileSync(join(__dirname,"nodes.html"),"utf8");
const math=html.match(/<script id="node-math">([\s\S]*?)<\/script>/)[1];
const view=html.match(/<script id="node-view">([\s\S]*?)<\/script>/)[1];
const lab=runInNewContext(math+"\n;Nodes");
const signature=r=>[r.trace,r.B,[...r.cycles]];
const archive=join(__dirname,"../../../artifacts/campaign59/nodecurves.json");

test("direct enumeration including infinity matches every archived coefficient and branch cycle",()=>{
  const data=JSON.parse(readFileSync(archive,"utf8"));
  for(const n of [3,5]) {
    const {forms,local,marked}=data[n];
    assert.equal(local.length,29);
    const primes=[...lab.primes].filter(p=>p<=127 && p!==n*n-2);
    assert.deepEqual(primes,local.map(x=>x[0]));
    assert.deepEqual(marked,primes.filter(p=>lab.scheduled(n,p,"pair")));
    for(const [p,a,b] of local) {
      const pair=lab.pair(n,p);
      assert.deepEqual(Array.from(pair,r=>[...r.coeff]),forms);
      assert.deepEqual(Array.from(pair,signature),[a,b]);
    }
  }
});

test("19 cancels +76 with −76, and the wrong sign produces +152",()=>{
  const pair=lab.pair(3,19);
  const [a,b]=pair.map(r=>r.values[0]);
  assert.deepEqual(Array.from(pair,signature),[[-4,42,[2,2,2]],[0,-34,[1,1,1,1,2]]]);
  assert.deepEqual([a.count,b.count,a.f,b.f],[24n,20n,4,8]);
  assert.deepEqual([a.total,b.total],[480n,480n]);
  assert.deepEqual([...lab.audit(a,b,1)[2]],[4n,76n,-4n,-76n,0n]);
  assert.equal(lab.audit(a,b,-1)[2][4],152n);
  for(const r of lab.pair(3,11)) assert.deepEqual([r.B,r.values[0].f],[8,2]);
  assert.throws(()=>lab.pair(3,7),/Unavailable/);
  assert.throws(()=>lab.pair(5,23),/Unavailable/);
});

// Factor the reciprocal quartic into T²−rT+p and T²−sT+p, with
// r+s equal to the trace and rs=B−2p. Work modulo X²−(r+s)X+rs.
function checkPowers(row,p) {
  const P=BigInt(p), sum=BigInt(row.trace), prod=BigInt(row.B)-2n*P;
  // The trace polynomials start at 2 and X, in constant-first coordinates.
  let [u,v,a,b]=[2n,0n,0n,1n];
  for(const r of row.values) {
    const q=P**BigInt(r.k);
    assert.equal(r.count,q+1n-2n*a-b*sum);
    assert.equal(r.B,2n*q+a*a+a*b*sum+b*b*prod);
    [u,v,a,b]=[a,b,-prod*b-P*u,a+sum*b-P*v];
  }
}

// Explicitly act on each of the 15 unordered pairs rather than counting swaps.
function nodes(cycles,k) {
  let start=0;
  const perm=[];
  for(const len of cycles){
    for(let i=0;i<len;i++) perm.push(start+(i+k)%len);
    start+=len;
  }
  assert.equal(start,6);
  let fixed=1;
  for(let i=1;i<6;i++) for(let j=0;j<i;j++) {
    if((perm[i]===i && perm[j]===j) || (perm[i]===j && perm[j]===i)) fixed++;
  }
  return fixed;
}

test("all 60 prime and pair settings, with 12 extension degrees each, satisfy the sign law",()=>{
  let checked=0;
  for(const n of [3,5]) for(const p of lab.primes) {
    if(p===n*n-2) continue;
    const pair=lab.pair(n,p);
    for(const row of pair) {
      assert.equal(BigInt(row.one),row.values[0].count);
      assert.equal(BigInt(row.two),row.values[1].count);
      checkPowers(row,p);
      for(const r of row.values) assert.equal(r.f,nodes(row.cycles,r.k));
    }
    const positive=BigInt(n*n-2)**BigInt((p-1)/2)%BigInt(p)===1n;
    for(let i=0;i<12;i++) {
      const [a,b]=pair.map(r=>r.values[i]);
      const active=positive && p%8===3 && i%2===0;
      assert.equal(a.total,b.total);
      assert.equal(a.bit!==b.bit,active);
      assert.equal(a.f!==b.f,active);
      assert.equal(a.B-b.B,a.q*BigInt(b.f-a.f));
      if(active) assert.deepEqual([a.f,b.f].sort(),[4,8]);
      checked++;
    }
  }
  assert.equal(checked,720);
  assert.ok(lab.pair(5,163)[0].values[11].total>2n**128n);
});

test("one prime per sign pattern distinguishes the four calendars",()=>{
  const examples=[19,3,11,163];
  assert.deepEqual(examples.map(p=>[...lab.signs(p)]),[[1,1],[1,-1],[-1,1],[-1,-1]]);
  for(const n of [3,5]) {
    for(const [plan,count] of [["none",0],["pair",2],["union",3],["quarter",4]]) {
      assert.equal(examples.filter(p=>lab.scheduled(n,p,plan)).length,count);
      assert.equal(lab.scheduled(n,5,plan),false);
    }
    for(const p of lab.primes) {
      const goal=[3,5].some(m=>lab.scheduled(m,p,"pair"));
      assert.equal(lab.scheduled(n,p,"union"),goal);
    }
  }
});

test("offline view wires up the prime, degree, pair, reservation and sign controls",()=>{
  assert.doesNotMatch(html,/<script[^>]*\bsrc=|https?:\/\/|fetch\(|localStorage|XMLHttpRequest/);
  const fields={};
  const make=()=>({
    dataset:{},events:{},appendChild(b){fields[b.id]=b;},
    setAttribute(k,v){this[k]=v;},addEventListener(k,f){this.events[k]=f;},
    scrollIntoView(){}
  });
  for(const [,id] of html.matchAll(/ id="([^"]+)"/g)) fields[id]=make();
  const buttons=[...html.matchAll(/<button data-(\w+)="([^"]+)"/g)]
    .map(([,k,v])=>({...make(),dataset:{[k]:v}}));
  const document={
    getElementById(id){assert.ok(id in fields,id);return fields[id];},
    querySelectorAll(s){return buttons.filter(b=>s.includes("[data-"+Object.keys(b.dataset)[0]+"]"));},
    createElement:make
  };
  runInNewContext(view,{Nodes:lab,document});
  const press=(k,v)=>buttons.find(b=>b.dataset[k]===v).events.click();
  const diff=()=>fields.verdict.dataset.diff==="true";
  assert.equal(fields.total.textContent,"480");
  assert.ok(diff());
  press("sign","-1");
  assert.match(fields.result.textContent,/\+152/);
  assert.equal(fields.total.textContent,"480");
  fields.degree1.events.click();
  assert.ok(!diff());
  fields.degree0.events.click();
  press("plan","none");
  assert.ok(!diff());
  press("plan","pair");
  assert.ok(diff());
  press("p","11");
  assert.ok(!diff());
  press("n","5");
  assert.ok(diff());
  fields.cell3.events.click();
  assert.ok(!diff());
  press("plan","quarter");
  assert.ok(!diff());
  assert.equal(fields.cell3.className,"paid here");
  fields.prime.value="7";
  fields.prime.events.change();
  press("n","3");
  assert.equal(fields.prime.value,"19");
  fields.reset.events.click();
  assert.equal(fields.audit.dataset.wrong,"false");
});
