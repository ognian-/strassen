"use strict";

const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const {runInNewContext}=require("node:vm");
const {test}=require("node:test");
const page=readFileSync(join(__dirname,"warning.html"),"utf8");
const scripts=Object.fromEntries([...page.matchAll(/<script id="([^"]+)"[^>]*>([\s\S]*?)<\/script>/g)].map(m=>[m[1],m[2]]));
const engine=runInNewContext(scripts.math+"\n;Reports");
const data=JSON.parse(scripts.tables);
function table(name){
  // Read integers beyond the safe range directly as decimal strings.
  const text=readFileSync(join(__dirname,"../../../artifacts/campaign60/"+name+".json"),"utf8");
  return JSON.parse(text.replace(/\b\d{16,}\b/g,x=>'"'+x+'"'));
}
test("every menu, report, and loss matches the integer tables",()=>{
  const saved=table("upgrade"), pairs=table("bitbybit");
  for(const [name,d] of Object.entries(data)){
    assert.deepEqual(d.stock,saved[name].supplements);
    assert.deepEqual(d.lowest,saved[name].reserve.by_address);
    assert.deepEqual(d.masks,saved[name].reserve.served_masks.map(String));
    assert.deepEqual(d.codes,pairs[name].map(([a,b,x,s])=>[a,b,x,String(s)]));
    for(let p=0;p<4;p++){
      const expected=p<3?pairs[name][p].slice(0,2):[pairs[name][0][0],pairs[name][2][1]];
      assert.deepEqual(Array.from(engine.sums(d,p)),expected);
      const positions=new Map();
      let count=0;
      for(let i=0;i<72;i++){
        const result=engine.read(d,p,i);
        if(result.early[0]!==result.late[0][0])count++;
        for(const [bits,menu] of Object.values(result)){
          assert(engine.bit(d.masks[menu],i));
          if(i===14)assert.equal(menu,63);
          if(positions.has(bits))assert.equal(positions.get(bits),menu);
          positions.set(bits,menu);
        }
      }
      assert.equal(count!==0,p===3);
    }
  }
});

test("selected address survives a change of installation and policy",()=>{
  function fake(){
    return {children:[], listeners:{},value:"advanced",
      setAttribute(k,v){this[k]=String(v)},appendChild(e){this.children.push(e)},
      addEventListener(k,f){this.listeners[k]=f}};
  }
  const tabs=Array.from({length:4},fake);
  const items={tables:{textContent:scripts.tables}};
  const document={getElementById(k){return items[k]??=fake()},
    createElement:fake,querySelectorAll(){return tabs}};
  runInNewContext(scripts.math+"\n"+scripts.view,{document});
  assert.equal(items.grid.children.length,72);
  for(const key of ["first","advanced"]){
    items.plate.value=key;
    items.plate.listeners.change();
    for(const tab of tabs){
      tab.listeners.click();
      items.fallback.listeners.click();
      assert.match(items.about.textContent,/14 · minimum 6/);
      assert.match(items.early.innerHTML,/buy 6/);
      items.grid.children[58].listeners.click();
      assert.match(items.about.textContent,/58/);
    }
  }
});
