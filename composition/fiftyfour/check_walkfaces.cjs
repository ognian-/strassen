// Optional, standalone interaction check using Node's built-in libraries.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const page = fs.readFileSync(path.join(__dirname, "../campaign54_walkfaces.html"), "utf8");
const nodes = Object.fromEntries([...page.matchAll(/id="(\w+)"/g)].map(m => [m[1], {}]));
nodes.size.value = 6;
const model = {
  document: { getElementById: id => nodes[id] },
};
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0], model);
const canonical = a => {
  const i = a.indexOf(0);
  return [...a.slice(i), ...a.slice(0, i)];
};
let num = 0;
for (let n = 3; n <= 21; n++) {
  const { edges, faces } = model.instance(n);
  nodes.size.value = n;
  nodes.size.oninput();
  assert.equal(edges.length, 3 * n);
  assert.equal(Number(nodes.early.textContent), faces.length);
  for (const [i, face] of faces.entries()) {
    const { core, tours } = model.routes(edges, face);
    assert.notDeepEqual(...tours.map(t => canonical(t.ids)));
    for (const t of tours) {
      assert.deepEqual(t.ids.filter(e => !face.includes(e)), core);
      assert.equal(t.ids.length, 3 * n);
      for (const d of "END")
        assert.equal(t.ids.filter(j => edges[j][2] === d).length, n);
    }
    nodes.map.onclick({target: {dataset: {index: i}}});
    assert.notEqual(nodes.tourA.innerHTML, nodes.tourB.innerHTML);
    nodes.toggle.onclick();
    assert.equal(nodes.tourA.innerHTML, nodes.tourB.innerHTML);
    nodes.toggle.onclick();
    num++;
  }
}
assert.equal(num, 368);
console.log(num, "face selections and contractions passed");
