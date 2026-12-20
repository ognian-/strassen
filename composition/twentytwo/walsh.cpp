// The Python builder supplies the XIX raw parser and signed supply tables.
// A state includes the actual dependency mask. For the same future,
// a strict superset cannot lower the score or hide a missing name.
#include "projection.h"
using List = vector<M>;
long long reduced = 0, original = 0;
void thin(List &v) {
  compress(v);
#ifdef UNTHINNED
  return;
#endif
  original += v.size();
  List keep;
  for (M e : v) {
    bool seen = false;
    for (M a : keep)
      if ((e & a) == a) {
        seen = true;
        break;
      }
    if (!seen)
      keep.push_back(e);
  }
  swap(v, keep);
  reduced += v.size();
}
int main() {
#include "supply.h"
  vector<vector<List>> wide(h, vector<List>(n));

  for (int id = 0; id < h; id++) {
    auto &a = arms[id];
    for (int v = 0; v < n; v++) {
      auto &r = a.reps[v];
      thin(r.two);
      thin(r.three);
      thin(r.both);
      thin(r.doubled);
      thin(r.two_signs);
      for (int u = 0; u < n; u++)
        for (int s : {1, -1}) {
          auto t = abs(names[v] + s * names[u]);
          if (t && !(t % 2) && address.count(t / 2) && address.count(t)) {
            M m = a.deps[u] | a.deps[address.at(t)];
            if (m != absent)
              wide[id][v].push_back(m);
          }
        }
      thin(wide[id][v]);
    }
  }
  long long tested[17] = {}, options[17] = {};
  vector<int> witness[17];
  while (p--) {
    int tail, m;
    cin >> tail >> m;
    vector<int> need(m);
    for (int &i : need)
      cin >> i;
    if (tail > 26)
      continue;
    for (int id = 0; id < h; id++) {
      auto &a = arms[id];
#ifdef CONTROL
      if (id != 0 && id != 160 && id != 211 && id != 241)
        continue;
#endif
      int nf = 0, no = 0, forced[5], opt[64];
      M fixed = 0;
      assert(need.size() <= 64);
      for (int v : need) {
        if (a.deps[v] == absent) {
          if (nf == 4 || a.reps[v].three.empty()) {
            nf = 5;
            break;
          }
          forced[nf++] = v;
        } else if (a.deps[v] && !a.reps[v].three.empty())
          opt[no++] = v;
        else
          fixed |= a.deps[v];
      }
      if (nf > 4 || nf + no < 2)
        continue;
      auto pick = [&](auto &self, int step, int k, M dep) -> void {
        if (tail + __builtin_popcountll(dep) > 26 || k + no - step < 2)
          return;
        if (step < no && k < 4) {
          forced[k] = opt[step];
          self(self, step + 1, k + 1, dep);
          self(self, step + 1, k, dep | a.deps[opt[step]]);
          return;
        }
        while (step < no)
          dep |= a.deps[opt[step++]];
        auto valid = [&](M b) {
          if (tail + __builtin_popcountll(b) > 26)
            return false;
          for (int i = 0; i < k; i++)
            if ((a.deps[forced[i]] & b) == a.deps[forced[i]])
              return false;
          return true;
        };
        if (!valid(dep))
          return;
        auto report = [&](int row, M b) {
          tested[row]++;
          if (!valid(b))
            return;
          if (tail + __builtin_popcountll(b) < best[row]) {
            witness[row] = {p, id, tail};
            witness[row].insert(witness[row].end(), forced, forced + k);
          }
          score(row, tail, b);
        };
        auto fill = [&](int row, int i, const List &u, int j = -1,
                        const List *v = nullptr) {
          options[row]++;
          auto join = [&](auto &g, int t, M b) -> void {
            if (t == k) {
              report(row, b);
              return;
            }
            if (!valid(b))
              return;
            auto &options = t == i ? u : (t == j ? *v : a.reps[forced[t]].two);
            for (M d : options)
              g(g, t + 1, b | d);
          };
          join(join, 0, dep);
        };
        int related = 0;
        for (int i = 0; i < k; i++)
          for (int j = 0; j < i; j++)
            for (int l = 0; l < j; l++) {
              long long v = names[forced[i]], w = names[forced[j]],
                        z = names[forced[l]];
              if (abs(v + w) == abs(z) || abs(v - w) == abs(z))
                related |= (1 << i) | (1 << j) | (1 << l);
            }
        if (k == 4 && !related)
          return;
        if (k == 4)
          fill(8, 0, a.reps[forced[0]].two);
        for (int i = 0; i < k; i++) {
          auto &r = a.reps[forced[i]];
          if (k == 3 || (k == 4 && (related >> i & 1))) {
            int base = (k == 3 ? 0 : 4);
            fill(base, i, r.three);
            for (int j = 0; j < k; j++)
              if (i != j)
                fill(base + 1, i, r.three, j, &a.reps[forced[j]].both);
            fill(base + 2, i, r.two_signs);
            fill(base + 3, i, r.doubled);
          }
          if (k == 4 || tail + __builtin_popcountll(dep) > 28 - k)
            continue;
          if (!wide[id][forced[i]].empty())
            fill(k == 2 ? 10 : 9, i, wide[id][forced[i]]);
          // A credited sum of two credited roots, both needed at this boundary.
          if (k == 2) {
            options[11]++;
            for (int j : need)
              for (int l : need) {
                if (a.deps[j] == absent || a.deps[l] == absent ||
                    j == forced[0] || j == forced[1] || l == forced[0] ||
                    l == forced[1])
                  continue;
                if (abs(names[j] + names[l]) == abs(names[forced[i]]) ||
                    abs(names[j] - names[l]) == abs(names[forced[i]]))
                  for (M d : a.reps[forced[1 - i]].two)
                    report(11, dep | d);
              }
          }
          // Cover two members of a missing related triple. The remaining
          // member can be required by the other suffix. A third omission,
          // if present, uses a separate root.
          for (int j = 0; j < i; j++) {
            if (r.two.empty() || a.reps[forced[j]].two.empty())
              continue;
            auto get = [&](long long t) -> M {
              auto it = address.find(abs(t));
              return it == address.end() ? absent : a.deps[it->second];
            };
            for (int sign : {1, -1}) {
              long long v = names[forced[i]], w = sign * names[forced[j]],
                        z = v + w;
              if (!address.count(abs(z)) || abs(z) == abs(v) ||
                  abs(z) == abs(w))
                continue;
              // Positive control. Each missing name has an independent
              // two-term supply. Do not yet require shared signed roots.
              int last = address.at(abs(z));
              options[14]++;
              if (k == 2) {
                for (M b0 : r.two)
                  for (M b1 : a.reps[forced[j]].two)
                    for (M b2 : a.reps[last].two)
                      report(14, dep | b0 | b1 | b2);
              } else {
                // If all three are in this boundary, XX already rules out
                // a score 25 with two-term supplies.
                if (last == forced[3 - i - j]) {
                  fill(15, i, r.two);
                  continue;
                }
              }
              for (int flag = 0; flag < 3; flag++) {
                // Select T, other two now sum to T.
                long long T = flag == 0 ? z : (flag == 1 ? v : w), V = v;
                long long W = T - V;
                // T,V,W all occurred as omissions. The other root in
                // the short suffix is V when T is short.
                if (flag == 1) {
                  V = -w;
                  W = z;
                }
                if (flag == 2) {
                  V = -v;
                  W = z;
                }
                for (int r0 = 0; r0 < n; r0++)
                  if (a.deps[r0] != absent) {
                    for (int s : {1, -1}) {
                      long long A = s * names[r0], B = T - A;
                      if (abs(A) == abs(B) || abs(A) == abs(z) ||
                          abs(B) == abs(z))
                        continue;
                      options[k == 2 ? 12 : 13]++;
                      M t = dep | a.deps[r0] | get(B) |
                            get(A + (flag ? -V : V)) | get(B + W);
                      if (!valid(t))
                        continue;
                      if (k == 2)
                        report(12, t);
                      else
                        for (M d : a.reps[forced[3 - i - j]].two)
                          report(13, t | d);
                    }
                  }
              }
            }
          }
        }
      };
      pick(pick, 0, nf, fixed);
    }
  }
  cout << original << " " << reduced << "\n";
  for (int i = 0; i < 16; i++) {
    cout << best[i] << " " << counts[i] << " " << tested[i] << " "
         << options[i];
    for (int a : witness[i])
      cout << " " << a;
    cout << "\n";
  }
}
