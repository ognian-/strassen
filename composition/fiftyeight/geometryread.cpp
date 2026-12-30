// Read term-reference lists only. No NDJSON, proof checking or Lean libraries.
// Build and run with assertions enabled. The output is a compact incidence
// table.
#include <algorithm>
#include <array>
#include <cassert>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <string_view>
#include <vector>

using U = uint32_t;
using Text = std::string_view;
using Row = std::array<U, 3>;
using std::string;
using std::vector;

static Text take(Text &x, char c) {
  auto p = x.find(c);
  auto a = x.substr(0, p);
  x.remove_prefix(p == Text::npos ? x.size() : p + 1);
  return a;
}
static U num(Text x) {
  U n = 0;
  auto r = std::from_chars(x.data(), x.data() + x.size(), n);
  assert(r.ec == std::errc{} && r.ptr == x.data() + x.size());
  return n;
}
struct Node {
  string key;
  U start = 0, mid = 0, end = 0, group = 0, cut = 0, edit = 0;
  bool old = false, present = false, kept = false;
  Row seen{};
};
struct Graph {
  vector<Node> nodes{Node()};
  vector<U> ids, arcs;
  vector<vector<U>> alt;
  vector<string> names;
  vector<U> calls;
  string dir, tag;
  U n = 0, old_count = 0, kept_count = 0;
  Graph(string d, string s, vector<string> r) : names(r), dir(d), tag(s) {
    n = names.size();
    calls.resize(n);
    alt.resize(n);
    nodes.reserve(650000);
    ids.reserve(3600000);
    arcs.reserve(27000000);
  }

  void load(string file, bool old) {
    std::ifstream in(dir + "/" + file);
    assert(in);
    string line;
    vector<U> refs;
    U first = 0, q = 0;
    bool rec = false;
    while (std::getline(in, line)) {
      Text x = line;
      U raw = num(take(x, '\t'));
      auto kind = take(x, '\t');
      auto name = take(x, '\t');
      Text key = Text(line).substr(0, line.size() - x.size() - 1);
      Text type = take(x, '\t');
      if (raw >= ids.size())
        ids.resize(raw + 1);
      bool fresh = !ids[raw];
      if (fresh) {
        ids[raw] = nodes.size();
        nodes.emplace_back();
      }
      U j = ids[raw];
      Node &v = nodes[j];
      if (fresh) {
        v.key = key;
        v.old = old;
        if (old) {
          ++old_count;
          for (U z = 0; z < n; ++z)
            if (name == names[z]) {
              assert(!calls[z] && kind == "thm");
              calls[z] = j;
              v.cut = z + 1;
            }
          // tpu is an enclosing theorem. Its body references a separate edit.
          if (tag == "tpu") {
            if (name == "SolubleTowers.M.assembled_auxiliary_statement") {
              assert(n == 1 && kind == "thm");
              v.edit = 1;
            }
          } else {
            v.edit = v.cut;
          }
        }
      } else
        assert(!old && v.old && v.key == key && !v.present);
      if (!old) {
        v.present = true;
        v.group = j;
        if (kind == "types") {
          if (!first || rec)
            first = j;
          rec = false;
        } else if (kind == "ctors" || kind == "recs") {
          assert(first && (kind == "recs" || !rec));
          rec = kind == "recs";
        } else {
          assert(!first || rec);
          first = 0;
        }
        if (first && first != j) {
          assert(nodes[first].old == v.old);
          std::swap(nodes[first].group, v.group);
        }
        if (kind == "quot") {
          if (q)
            std::swap(nodes[q].group, v.group);
          q = j;
        }
      }
      refs.clear();
      while (!type.empty())
        refs.push_back(num(take(type, ',')));
      U m = refs.size();
      while (!x.empty())
        refs.push_back(num(take(x, ',')));
      if (fresh) {
        v.start = arcs.size();
        v.mid = v.start + m;
        arcs.insert(arcs.end(), refs.begin(), refs.end());
        v.end = arcs.size();
      } else {
        assert(v.mid - v.start == m);
        assert(
            std::equal(refs.begin(), refs.begin() + m, arcs.begin() + v.start));
        if (v.edit) {
          assert(alt[v.edit - 1].empty());
          alt[v.edit - 1].assign(refs.begin() + m, refs.end());
        } else
          assert(std::equal(refs.begin() + m, refs.end(), arcs.begin() + v.mid,
                            arcs.begin() + v.end));
      }
    }
    assert(in.eof() && (!first || rec));
  }

  void walk(string keep) {
    std::ifstream in(dir + "/" + keep);
    assert(in);
    string line;
    while (std::getline(in, line)) {
      Text x = line;
      Node &v = nodes.at(ids.at(num(take(x, '\t'))));
      assert(!v.kept && v.key == line);
      v.kept = true;
      ++kept_count;
    }
    assert(in.eof());
    for (U j = 1; j < nodes.size(); ++j)
      assert(nodes[j].present);
    for (U j = 0; j < n; ++j) {
      assert(calls[j] && !alt[j].empty());
      nodes[calls[j]].seen.fill(((1u << n) + 1) << j);
    }
    U lo = (1u << n) - 1, hi = lo << n;
    for (auto &id : arcs) {
      id = ids.at(id);
      assert(id);
    }
    for (auto &r : alt)
      for (auto &id : r) {
        id = ids.at(id);
        assert(id);
      }
    bool again = true;
    while (again) {
      again = false;
      for (U j = nodes.size() - 1; j; j--) {
        auto &v = nodes[j];
        if (!v.seen[2])
          continue;
        auto src = v.seen;
        if (v.cut)
          src.fill(((1u << n) + 1) << (v.cut - 1));
        auto add = [&](U i, U mode, U mask) {
          auto &dst = nodes[i].seen;
          for (U k = mode; k < 3; ++k) {
            U b = src[k] & mask;
            if (i > j && (b & ~dst[k]))
              again = true;
            dst[k] |= b;
          }
        };
        for (U k = v.start; k < v.mid; ++k)
          add(arcs[k], 1, lo | hi);
        for (U k = v.mid; k < v.end; ++k)
          add(arcs[k], 0, v.edit ? lo : lo | hi);
        if (v.edit)
          for (U i : alt[v.edit - 1])
            add(i, 0, hi);
        if (v.group != j)
          add(v.group, 2, lo | hi);
      }
    }
    std::cout << "S " << tag << ' ' << n << ' ' << old_count << ' '
              << kept_count << ' ' << nodes.size() - 1 << '\n';
    for (U i : calls) {
      auto &a = nodes[i].seen;
      std::cout << "R " << a[0] << ' ' << a[1] << ' ' << a[2] << '\n';
    }
    std::map<Row, U> counts;
    for (U i = 1; i < nodes.size(); ++i) {
      auto &v = nodes[i];
      assert(!(v.seen[0] & ~v.seen[1]) && !(v.seen[1] & ~v.seen[2]));
      assert(bool(v.seen[2] & lo) == v.old && bool(v.seen[2] & hi) == v.kept);
      ++counts[v.seen];
    }
    for (auto [a, count] : counts)
      std::cout << "C " << a[0] << ' ' << a[1] << ' ' << a[2] << ' ' << count
                << '\n';
    std::cout.flush();
  }
};
static vector<string> picks(string file) {
  std::ifstream in(file);
  assert(in);
  vector<string> out;
  string s;
  while (std::getline(in, s)) {
    assert(s[1] == '\t');
    out.push_back(s.substr(2));
  }
  assert(in.eof());
  return out;
}

int main(int argc, char **argv) {
#ifdef NDEBUG
#error Enable assertions
#endif
  assert(argc >= 3);
  string dir = argv[1];
  for (int k = 2; k < argc; ++k) {
    string tag = argv[k];
    if (tag == "intersection") {
      auto names = picks(dir + "/intersection.pick");
      std::set<string> wanted(names.begin(), names.end());
      assert(wanted.size() == names.size());
      std::ifstream in(dir + "/intersection.keep");
      string line;
      U size = 0;
      while (std::getline(in, line)) {
        Text x = line;
        take(x, '\t');
        take(x, '\t');
        wanted.erase(string(x));
        ++size;
      }
      assert(in.eof() && wanted.empty());
      std::cout << "I " << names.size() << ' ' << size << '\n';
      continue;
    }
    vector<string> calls;
    if (tag == "s1")
      calls = {"SolubleTowers.step1"};
    else
      calls = picks(dir + "/" + tag + ".pick");
    assert(calls.size() == (tag == "five" ? 5 : 1));
    string mod = tag == "five" ? "joint" : tag + "alt";
    Graph g(dir, tag, calls);
    g.load(tag + ".tsv", true);
    g.load(mod + ".raw.tsv", false);
    g.walk(mod + ".keep");
  }
}
