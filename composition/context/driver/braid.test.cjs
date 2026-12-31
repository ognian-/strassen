// Run with node --test composition/context/driver/braid.test.cjs
"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const html = readFileSync(join(__dirname, "braid.html"), "utf8");
const script = html.match(/<script id="braid-math">([\s\S]*?)<\/script>/);
assert.ok(script, "The standalone page must expose its pure braid functions");
const engine = runInNewContext(script[1] + "\n;BraidMath");

function archive(name) {
  const file = join(__dirname, "../../../artifacts/campaign59", name + ".json");
  // The only strings in these records are keys and braid words. Preserve
  // every long integer before JSON.parse could round the Smith factors.
  return JSON.parse(readFileSync(file, "utf8").replace(/-?\d{16,}/g, '"$&"'));
}

const quartet = archive("colourcheck").quartet;
const large = archive("colourbits")[1];

// Work on all three colours, independently of the reduced matrix method.
function propagate(word, p, initial, record) {
  const t = initial.slice();
  for (let k = word.length - 1; k >= 0; --k) {
    const c = word[k];
    const left = c.toLowerCase() === "a" ? 0 : 1;
    const over = c === c.toLowerCase() ? left : left + 1;
    const under = 2 * left + 1 - over;
    const outgoing = (2 * t[over] - t[under] + p) % p;
    t[under] = t[over];
    t[over] = outgoing;
    if (record) record.push(t.slice());
  }
  return t;
}

function directCount(word, p, matrix) {
  let total = 0;
  for (let x = 0; x < p; ++x) {
    for (let y = 0; y < p; ++y) {
      for (let z = 0; z < p; ++z) {
        const seed = [x, y, z];
        const output = propagate(word, p, seed);
        assert.deepEqual([...engine.apply(matrix, p, seed)], output);
        const [u, v, w] = output;
        if (x === u && y === v && z === w) ++total;
      }
    }
  }
  return total;
}

test("the four signed words, all 202 crossings and every input triple", () => {
  assert.equal(quartet.readings.length, 4);
  for (const [index, [word, first, second, counts]] of quartet.readings.entries()) {
    const bits = index.toString(2).padStart(2, "0");
    assert.equal(engine.word(bits), word);
    assert.equal(word.length, 202);
    assert.equal(BigInt(first) * BigInt(second), 192726743763874550958704769485n);
    for (const [p, expected] of [[3, 3], [5, 25], [7, counts[0]], [11, counts[1]], [13, 13]]) {
      const matrix = engine.transfer(bits, p);
      assert.equal(directCount(word, p, matrix), expected);
      assert.equal(engine.count(bits, p), expected);
      const [a, b, c, d] = matrix;
      for (const seed of [[1, 1, 0], [1, 0, 0], [0, 1, 2], [p - 1, p - 1, p - 1]]) {
        const steps = [seed.slice()];
        const [x, y, z] = propagate(word, p, seed, steps);
        const trace = engine.trace(bits, p, seed.slice());
        assert.deepEqual(Array.from(trace, s => [...s]), steps);
        const u = (seed[1] - seed[2] + p) % p;
        const v = (seed[0] - seed[1] + p) % p;
        assert.equal((a * u + b * v) % p, (y - z + p) % p);
        assert.equal((c * u + d * v) % p, (x - y + p) % p);
      }
    }
  }
});

test("the marked input (0,1,2) reads two bits even when counts at 13 agree", () => {
  const seed = [0, 1, 2];
  const outputs = new Set();
  for (const bits of ["00", "01", "10", "11"]) {
    const marked = p => engine.apply(engine.transfer(bits, p), p, seed);
    const read = p => marked(p).every((v, i) => v === seed[i]) ? "0" : "1";
    assert.equal(read(7) + read(11), bits);
    assert.equal(engine.count(bits, 13), 13);
    outputs.add(marked(13).join(","));
  }
  assert.equal(outputs.size, 4);
});

test("the eight positive braids match the exact archive at each selected prime", () => {
  assert.equal(large.records.length, 8);
  assert.equal(BigInt(large.crossings), 2099751055216000032n);
  for (const [word, results] of large.records) {
    const bits = word.join("");
    for (const [j, p] of [17, 41, 113].entries()) {
      const [matrix, , count] = results[j];
      assert.deepEqual([...engine.transfer(bits, p)], matrix);
      assert.equal(engine.count(bits, p), count);
      assert.equal(count, p ** (3 - word[j]));
    }
    assert.equal(engine.count(bits, 3), 27);
    assert.equal(engine.count(bits, 5), 5);
  }
});

const phase = runInNewContext(script[1] + "\n;PhaseLab");
const family = ["00", "01", "10", "11"];

test("phase exponents from propagated colours solve the two cut equations", () => {
  for (const [k, bits] of family.entries()) {
    const word = quartet.readings[k][0];
    const seen = new Set();
    for (let u = 0; u < 13; ++u) {
      for (let v = 0; v < 13; ++v) {
        const [a,b,c] = propagate(word, 13, [(u+v)%13,u,0]);
        const x = (u-b+c+13)%13, y = (v-a+b+13)%13;
        seen.add(13*x+y);
        const area = (7 * (x*v-y*u) % 13 + 13) % 13;
        assert.equal(phase.area(bits,x,y), area);
        assert.equal(area === 0, x+y === 0);
      }
    }
    assert.equal(seen.size, 169);
    assert.equal(phase.area(bits,1,0), 7);
    assert.equal(phase.area(bits,1,2), [4,10,6,5][k]);
  }
});

test("phase dial tracks ambiguity as calibration changes", () => {
  for (const bits of family) {
    for (const [law, expected] of [
      ["known", [4,4,1,1,1]], ["shared",[4,4,1,1,1]],
      ["once",[4,4,4,2,1]], ["fresh",[4,4,4,4,4]]
    ]) {
      const accepts = probes => phase.infer(law, phase.read(bits,law,[...probes])).filter(r=>r.ok);
      for (let n=0; n<=4; n++) {
        const list = accepts("ABAB".slice(0,n));
        assert.ok(list.some(r=>r.bits===bits));
        assert.equal(list.length, expected[n], bits+" "+law+" "+n);
      }
      assert.equal(accepts("B").length, law==="known"?1:4);
    }
  }
  for(const [,body] of html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)) {
    assert.doesNotThrow(()=>new Function(body));
  }
});
