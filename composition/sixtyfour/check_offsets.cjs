// Run the inline display logic against the Python certificates, without a browser.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const page = fs.readFileSync(path.join(__dirname, "offsets.html"), "utf8");
const script = page.split("<script>")[1].split("</script>")[0];
const archive = require("../../artifacts/campaign64/menus.json");
const expected = archive.find(row => row.stations === 300).mask_pairs;

const values = {n: 300, width: 150, requests: "01", step: 1, first: 1};
const inputs = {};
let mode = "all";
function element(id) {
  return inputs[id] ??= {
    value: values[id],
    classList: {toggle(_, red) { this.red = red; }},
    elements: {namedItem: () => ({value: mode})},
    addEventListener() {},
  };
}
const context = vm.createContext({document: {getElementById: element}});
vm.runInContext(script, context);
const rows = vm.runInContext("rows", context);
assert.equal(rows.length, 300);
rows.forEach((mask, i) => assert.equal(mask, expected[i][0]));

let messages = 0;
for (let i = 0; i < 300; i += 29) {
  for (let j = 1; j < 300; j += 23) {
    for (const requests of ["00", "01", "11", "10"]) {
      element("first").value = i + 1;
      element("step").value = j;
      element("requests").value = requests;
      context.pairDraw();
      const entry = Number(element("decision").textContent.match(/[0-9]+/)[0]) - 1;
      assert(entry >= 0 && entry < 12);
      for (let k = 0; k < 2; k++) {
        const failed = expected[(i + k*j) % 300][Number(requests[k])];
        assert.equal((failed >> entry) & 1, 0);
      }
      messages++;
    }
  }
}

let widths = 0;
for (mode of ["all", "late", "omit"]) {
  for (const n of [250, 300, 800]) {
    for (let w = 60; w <= 220; w += 5) {
      element("n").value = n;
      element("width").value = w;
      context.draw();
      const fails = (w > 100 && mode === "all") || (w > 200 && mode === "omit");
      assert.equal(element("status").classList.red, fails);
      widths++;
    }
  }
}
console.log(messages, "displayed messages confirmed");
console.log(widths, "width states checked");
