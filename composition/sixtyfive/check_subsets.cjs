"use strict";
// Run with node check_subsets.cjs. The HTML itself has no runtime dependencies.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname,"subsets.html"),"utf8");
const ref = JSON.parse(fs.readFileSync(path.resolve(__dirname,"../../artifacts/campaign65/subsets.json")));
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
assert.equal(scripts.length,1);
assert.doesNotMatch(html,/<script[^>]+src=|https?:\/\/|fetch\(/);
for (const url of ["../campaign65_subsets.md","../sixtyfour/offsets.html#menu"]) {
  assert(html.includes('href="'+url+'"'));
  assert(fs.existsSync(path.resolve(__dirname,url.split("#")[0])));
}
let focus;
function makeElement(tag) {
  return {tag, style:{}, dataset:{}, attrs:{}, children:[],
    append(...items){this.children.push(...items);},
    replaceChildren(...items){this.children=items;},
    setAttribute(k,v){this.attrs[k]=String(v);},
    focus(){focus=this;}, scrollIntoView(){},
    click(){assert(!this.disabled); this.onclick(); assert.equal(focus,dom.prompt);}
  };
}
const dom = Object.fromEntries([...html.matchAll(/<([a-z0-9]+)[^>]*\sid="([^"]+)"/g)]
  .map(([,tag,id]) => [id,makeElement(tag)]));
const context = {document:{
  getElementById(id){assert(Object.hasOwn(dom,id));return dom[id];},
  createElement:makeElement
}};
vm.runInNewContext(scripts[0][1]+"\nthis.view = {groups,root,leaves,nodes,closest,get current(){return current;}};",context);
const {view} = context;
assert.deepEqual(Array.from(view.groups, a => a.length), Object.values(ref.names_by_degree));
assert.equal(view.nodes.length,ref.nodes.length);
assert.deepEqual(Array.from(view.leaves,x => x.family.size),ref.terminal_upper_bounds);
assert.equal(dom.branches.children.length,24);
const totals = [];
let decisions=0;
function checkDisplay(node) {
  assert.equal(view.current,node);
  assert.equal(+dom.remaining.textContent,node.family.size);
  assert.equal(dom.back.disabled,node===view.root);
  assert.equal(dom.reset.disabled,node===view.root);
  assert.equal(dom.choices.children.length,node.children.length);
  assert.equal(dom.done.hidden,!node.leaf);
  assert.equal((dom.grids.innerHTML.match(/<rect /g)||[]).length,521);
  assert.equal((dom.grids.innerHTML.match(/fill="var\(--teal\)"/g)||[]).length,node.family.size);
  assert.equal((dom.grids.innerHTML.match(/fill="var\(--rust\)"/g)||[]).length,
    node.parent ? node.parent.family.size - node.family.size : 0);
  assert.equal(dom.branches.children.filter(b => b.attrs["aria-pressed"]==="true").length,Number(!!node.leaf));
  assert.equal(dom.branches.children.filter(b => b.dataset.current==="true").length,
    view.leaves.filter(l => node.trail.every((s,i) => l.trail[i]===s)).length);
}
function visit(node) {
  checkDisplay(node);
  if (node.family.size<300) {
    assert.equal(node.children.length,0);
    totals.push(node.family.size);
    return;
  }
  const terms = ref.nodes[decisions++].split(" ");
  assert.equal(node.children.length,terms.length);
  assert.equal(terms.join("").length,7+terms.length);
  assert.equal(new Set(terms.join("")).size,terms.join("").length);
  for (const [j, t] of terms.entries()) {
    assert(node.family.has(t));
    const child=node.children[j];
    assert.equal(child.cut,t);
    // Compare from the end, independently of the viewer's forward alignment.
    for (const s of node.family) {
      let keep = s.length<t.length;
      for (let k=1; k<=t.length; k++) if(s.at(-k)<t.at(-k)) keep=true;
      assert.equal(child.family.has(s),keep);
    }
    dom.choices.children[j].click();
    visit(child);
    dom.back.click();
    checkDisplay(node);
  }
}
visit(view.root);
assert.deepEqual(totals,ref.terminal_upper_bounds);
assert.equal(decisions,9);
for (const [j, b] of dom.branches.children.entries()) {
  b.click(); checkDisplay(view.leaves[j]);
  dom.reset.click(); checkDisplay(view.root);
}
dom.near.click();
checkDisplay(view.closest);
assert.equal(+dom.remaining.textContent,298);
assert.equal(dom.delta.textContent,"2 short");
dom.back.click(); checkDisplay(view.closest.parent);
dom.reset.click(); checkDisplay(view.root);
console.log("Passed all 9 tests, 24 endings, exclusion counts, Back, Restart, Closest case and direct navigation.");
