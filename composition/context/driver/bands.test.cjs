// Run from the repository root with node --test composition/context/driver/bands.test.cjs
"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const html = readFileSync(join(__dirname,"bands.html"),"utf8");
const scripts = Object.fromEntries([...html.matchAll(/<script[^>]* id="([^"]+)">([\s\S]*?)<\/script>/g)]
  .map(([,id,contents]) => [id,contents]));
const engine = runInNewContext(scripts["band-math"]+"\n;Bands");
const single = JSON.parse(scripts.shortbands);
const double = JSON.parse(scripts.doubleball);
const rows = engine.load(single,double);
const settings = {mode:"point",gain:"unit",calibrate:false};
const close = (x,y,tol=1e-8) => assert.ok(Math.abs(x-y)<=tol,"got "+x+" expected "+y);

test("two full offline records match the campaign archives byte for byte", () => {
  for (const name of ["shortbands","doubleball"]) {
    const file = join(__dirname,"../../../artifacts/campaign59",name+".json");
    assert.equal(scripts[name],"\n"+readFileSync(file,"utf8"));
  }
  assert.equal(rows.length,27);
  assert.equal(double.length,27);
  const tags = rows.map(r => [r.d,r.law,r.k].join("/"));
  assert.equal(new Set(tags).size,27);
  for (const d of [4,5,6]) for (const law of ["weight","time","selected"]) for (const k of [8,12,16]) {
    assert.ok(tags.includes([d,law,k].join("/")));
  }
  assert.doesNotMatch(html,/<script[^>]*\bsrc=|https?:\/\/|fetch\(|localStorage|XMLHttpRequest/);
});

test("all 27 × 3 population readouts replay the nearest coefficients, including the coarse errors", () => {
  for (const mode of ["point","shared","fresh"]) {
    const misses = {8:0,12:0,16:0};
    for (const [j,r] of rows.entries()) {
      const observed = engine.measure(rows,{...r,...settings,mode});
      const order = double.find(v => v.dimension===r.d && v.law===r.law && v.k===r.k);
      const [, , , , c, , decision] = single.bands[j];
      close(observed.c,mode==="shared" ? order.coefficient : c);
      assert.equal(observed.decision,mode==="shared" ? order.decision : decision);
      assert.equal(observed.e,mode==="shared" ? r.d : r.d/2);
      if (observed.decision!==r.law) {
        misses[r.k]++;
        assert.equal(observed.decision,r.law==="time" ? "weight" : "time");
      }
    }
    assert.deepEqual(misses,{8:6,12:0,16:0});
  }
});

test("a synthetic exact two-term CDF cancels the tail, including the resonant logarithm", () => {
  // For 0 < s < 1 let F(s)=A s^(5/2)(1-cs), with remaining mass at 1.
  for (const e of [2,2.5,3,4,5,6]) for (const A of [.12,.78]) {
    const h = 1/64, c = .55;
    const q = [h,2*h,4*h].map(y => {
      const integral = a => a===0 ? -Math.log(y) : (1-y**a)/a;
      return y**e*(1+e*A*(integral(2.5-e)-c*integral(3.5-e)));
    });
    close(engine.recover(h,e,q).c,c,1e-10);
    // Alter the unknown coefficient of the nuisance term without refitting.
    const disturbed = q.map((x,i) => .32*x+.14*(2**i*h)**e);
    close(engine.recover(h,e,disturbed).c,c,1e-10);
  }
});

test("conditional covariance equals the scale share of hit variance", () => {
  const values = {};
  for (const r of rows) {
    const {between,within,share} = engine.measure(rows,{...r,...settings});
    assert.ok(0<share && share<1);
    const key = r.d+r.law;
    (values[key] ??= {})[r.k] = share;
    for (let j=0; j<3; j++) {
      const p=r.point[j], pair=r.shared[j];
      assert.equal(r.fresh[j],p*p);
      assert.ok(p*p < pair && pair < p);
    }
    const p = r.point[0];
    close((between+within)/(p*(1-p)),1,1e-14);
    close(share,(r.shared[0]-p*p)/(p*(1-p)),1e-14);
  }
  for(const [key,r] of Object.entries(values)) {
    assert.ok(r[16]<r[12] && r[12]<r[8],key);
    if(key[0]==="6") close(r[16],2/7,.005);
  }
});

test("common gain cancels, drift distorts the slope, matched references undo arbitrary drift", () => {
  for(const r of rows) for(const mode of ["point","fresh","shared"]) {
    const s = {...r,...settings,mode};
    const original = engine.measure(rows,s);
    const flat = engine.measure(rows,{...s,gain:"flat"});
    const drift = engine.measure(rows,{...s,gain:"drift"});
    const fixed = engine.measure(rows,{...s,gain:"drift",calibrate:true});
    close(flat.c,original.c,2e-7);
    assert.ok(Math.abs(drift.c-original.c)>1e-4);
    close(fixed.c,original.c,2e-7);
    assert.equal(fixed.decision,original.decision);
    const gains = [.37,.991,.625];
    const arbitrary = engine.read(r,gains,true);
    for(let i=0;i<3;i++) {
      close(arbitrary.references[i],gains[i],1e-15);
      close(arbitrary.inputs[mode][i]/original.q[i],1,1e-15);
    }
  }
  const time = {d:5,k:16,law:"time",mode:"shared",gain:"drift",calibrate:false};
  const contaminated = engine.measure(rows,time);
  assert.equal(contaminated.decision,"weight");
  const mismatched = {...contaminated.r, fresh:contaminated.r.fresh.slice()};
  mismatched.fresh[1] *= 1.00001;
  // A drift on only the reference channel manufactures an error in the correction.
  const inputs = engine.read(mismatched,[1,1,1],true).inputs;
  close(engine.recover(2**-16,5,inputs.shared).c,contaminated.c);
});

test("the no-hit probability retains tiny probabilities that round 1-p to 1", () => {
  const p = 1e-24;
  assert.equal(1-p,1);
  const {hits,empty} = engine.budget(p,1e24);
  close(hits,1,1e-14);
  close(empty,1/Math.E,1e-14);
});

test("live controls move the reading, intervention, calibration, cost and plot together", () => {
  // Exercise the real bindings on lightweight element doubles. No external DOM dependency.
  const element = () => ({
    dataset:{},style:{},handlers:{},clientWidth:660,
    addEventListener(event,handler){ this.handlers[event]=handler; },
    setAttribute(k,v){ this[k]=v; },
    scrollIntoView(){}
  });
  const nodes = {};
  for(const [,id] of html.matchAll(/ id="([^"]+)"/g)) {
    assert.ok(!(id in nodes),id);
    nodes[id]=element();
    nodes[id].textContent=scripts[id] || "";
  }
  const buttons = [...html.matchAll(/<button data-(\w+)="(\w+)"/g)].map(([,key,value]) => ({
    ...element(),dataset:{[key]:value}
  }));
  const document = {
    getElementById(id){ assert.ok(id in nodes,id); return nodes[id]; },
    querySelectorAll(selector){
      return buttons.filter(b => selector.split(",").includes("[data-"+Object.keys(b.dataset)[0]+"]"));
    }
  };
  const window = element();
  runInNewContext(scripts["band-view"],{Bands:engine,document,window});
  const press = (key,v) => buttons.find(b => b.dataset[key]===v).handlers.click();
  const reading = () => Number(nodes.estimate.textContent);
  assert.equal(reading(),3.47809);
  assert.equal(nodes.decision.textContent,"Weighting");
  press("k","12");
  assert.equal(reading(),4.11155);
  assert.equal(nodes.decision.textContent,"Time");
  press("mode","fresh");
  assert.equal(reading(),4.10597);
  const old = nodes.counts.innerHTML;
  nodes.budget.value = 24;
  nodes.budget.handlers.input();
  assert.notEqual(nodes.counts.innerHTML,old);
  assert.equal(reading(),4.10597);
  press("try","gain");
  assert.equal(nodes.decision.textContent,"Weighting");
  nodes.calibrate.checked = true;
  nodes.calibrate.handlers.change();
  assert.equal(nodes.decision.textContent,"Time");
  close(reading(),4.1632,.0001);
  press("law","selected");
  press("d","4");
  press("mode","point");
  assert.equal(reading(),5.41086);
  assert.equal(nodes.decision.textContent,"Selection");
  nodes.plot.clientWidth = 264;
  window.handlers.resize();
  assert.match(nodes.plot.innerHTML,/viewBox="0 0 264 193"/);
  assert.doesNotMatch(nodes.plot.innerHTML,/undefined|NaN/);
  nodes.reset.handlers.click();
  assert.equal(reading(),3.47809);
  assert.equal(nodes.calibrate.checked,false);
  assert.equal(buttons.filter(b=>b["aria-pressed"]==="true").length,5);
});

test("the two compensated control pairs produce seventh and ninth powers for a fresh-scale AND", () => {
  // Numerically check the proof with analytic baseline and perturbation integrals.
  const alpha=2.5, A=.5, q=1/16;
  const integral = (exponent,y,z) => exponent===0 ? Math.log(z/y) :
    (z**exponent-y**exponent)/exponent;
  for(const b of [2,2.5,3]) {
    const baseline = y => y**b*(1+b*(A*integral(alpha-b,y,1)+(1-A)*integral(-b,2*q,1)));
    const shift = (h,y,order) => {
      const t=alpha+1-b;
      if(order===7) {
        const compensation=b*A*q**(alpha+1)/(t*(1-2**(-b)));
        return b*y**b*(-A*integral(t,y,q)+compensation*integral(-b,q,2*q));
      }
      if(y>=h) return 0;
      return -b*A*y**b*(h*integral(t,y,h)-integral(t+1,y,h));
    };
    for(const order of [7,9]) for (const f of [.125,.5,1,2,4]) {
      const normalized = [8,10,12].map(k => {
        const h=2**-k, y=f*h;
        const p=baseline(y), delta=shift(h,y,order);
        const first=p*p, second=(p+delta)**2;
        const chi=(second-first)**2/(first*(1-first));
        const factored=delta**2*(2+delta/p)**2/(1-first);
        if(order===9 && f>=1) assert.equal(chi,0);
        // The literal difference of two squared probabilities loses p/|delta| in precision.
        else close(chi/factored,1,16*Number.EPSILON*p/Math.abs(delta));
        return factored/h**order;
      });
      if(normalized[0]>0) {
        close(normalized[2]/normalized[0],1,.025);
      }
    }
    // Let one threshold shrink faster than the other. The fixed-accuracy bound
    // remains uniform even as the ratio of the two hit probabilities diverges.
    for (const k of [8,12,16]) {
      const h=2**-k, v=4*h;
      const p=baseline(v), relative=shift(h,v,7)/p;
      const diagonal=p*p*(2*relative+relative**2)**2/(1-p*p);
      for (const y of [h*h,h/2,h,2*h]) {
        const q=baseline(y), r=shift(h,y,7)/q;
        const mixed=p*q*(relative+r+relative*r)**2/(1-p*q);
        assert.ok(0 < mixed && mixed < diagonal);
      }
    }
  }
});
