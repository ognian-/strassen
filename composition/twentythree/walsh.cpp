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
  vector<unordered_map<long long, List>> common(h);
  vector<vector<long long>> singles(h);

  for (int id = 0; id < h; id++) {
    auto &a = arms[id];

    auto &sums = common[id];
    for (int u = 0; u < n; u++)
      if (a.deps[u] != absent) {
        singles[id].push_back(names[u]);
        singles[id].push_back(-names[u]);
      }
    for (int u = 0; u < n; u++)
      if (a.deps[u] != absent)
        for (int w = 0; w < n; w++)
          if (a.deps[w] != absent)
            for (int p : {1, -1})
              for (int q : {1, -1})
                sums[p * names[u] + q * names[w]].push_back(a.deps[u] |
                                                            a.deps[w]);
    for (int v = 0; v < n; v++) {
      auto &r = a.reps[v];
      thin(r.two);
      thin(r.three);
      thin(r.both);
      thin(r.doubled);
      thin(r.two_signs);
      auto &four = wide[id][v];
      four = r.three;
      if (a.deps[v]) {
        for (auto &[u, list] : sums) {
          auto it = sums.find(names[v] - u);
          if (it == sums.end())
            continue;
          for (M e : list)
            for (M f : it->second)
              four.push_back(e | f);
        }
      }
      thin(four);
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
          if (nf == 3 || wide[id][v].empty()) {
            nf = 5;
            break;
          }
          forced[nf++] = v;
        } else if (a.deps[v] && !wide[id][v].empty())
          opt[no++] = v;
        else
          fixed |= a.deps[v];
      }
      if (nf > 3 || nf + no < 2)
        continue;
      auto pick = [&](auto &self, int step, int k, M dep) -> void {
        if (tail + __builtin_popcountll(dep) > 26 || k + no - step < 2)
          return;
        if (step < no && k < 3) {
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

        auto raw = [&](long long z) {
          auto it = address.find(abs(z));
          return it == address.end() ? absent : a.deps[it->second];
        };
        // The middle and last gates of the alternating chain share
        // the same two-term component, with either relative sign.
        for (int i = 0; i < k; i++)
          for (int j = 0; j < i; j++) {
            if (a.reps[forced[i]].three.empty() ||
                a.reps[forced[j]].three.empty())
              continue;
            if (k == 3 && a.reps[forced[3 - i - j]].two.empty())
              continue;
            for (auto h : singles[id]) {
              auto sum = names[forced[i]] + h;
              auto it = common[id].find(sum);
              if (!sum || it == common[id].end())
                continue;
              for (int sign : {1, -1}) {
                auto c = raw(sum + sign * names[forced[j]]);
                if (c == absent)
                  continue;
                for (auto r : it->second) {
                  auto b = dep | r | c | raw(h);
                  options[k + 4]++;
                  if (k == 2)
                    report(6, b);
                  else {
                    auto &d = a.reps[forced[3 - i - j]];
                    for (auto e : d.two)
                      report(7, b | e);
                    options[8]++;
                    for (auto e : d.both)
                      report(8, b | e);
                  }
                }
              }
            }
          }
        for (int i = 0; i < k; i++) {
          auto &r = a.reps[forced[i]];
          if (k == 2) {
            auto &f = wide[id][forced[i]];
            fill(0, i, f);
            fill(1, i, f, 1 - i, &a.reps[forced[1 - i]].both);
            continue;
          }
          for (int j = 0; j < k; j++)
            if (j != i) {
              int d = 3 - i - j;
              auto &t = a.reps[forced[j]];
              if (r.three.empty() || t.three.empty() ||
                  a.reps[forced[d]].two.empty())
                continue;
              fill(2, i, r.three, j, &t.three);
              fill(4, i, r.two_signs, j, &t.three);
              fill(5, i, r.doubled, j, &t.three);
              if (i < j) {
                options[3]++;
                for (M c : a.reps[forced[d]].both)
                  for (M b : r.three)
                    if (valid(dep | c | b))
                      for (M e : t.three)
                        report(3, dep | b | c | e);
              }
            }
        }
      };
      pick(pick, 0, nf, fixed);
    }
  }
  cout << original << " " << reduced << "\n";
  for (int i = 0; i < 9; i++) {
    cout << best[i] << " " << counts[i] << " " << tested[i] << " "
         << options[i];
    for (int a : witness[i])
      cout << " " << a;
    cout << "\n";
  }
}
