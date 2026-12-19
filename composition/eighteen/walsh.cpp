// Project the two-step mixed correction onto a single raw producer.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using V = array<int, 8>;
using M = uint64_t;
struct Arm {
  vector<M> deps;
  vector<vector<M>> three, both;
};
int main() {
  int N, H, P;
  cin >> N >> H >> P;
  vector<V> names(N);
  map<V, int> id;
  for (int i = 0; i < N; i++) {
    for (auto &t : names[i])
      cin >> t;
    id[names[i]] = i;
  }
  const M absent = ~M(0);
  vector<Arm> arms(H);
  auto add = [](V u, V v, int sign) {
    for (int i = 0; i < 8; i++)
      u[i] += sign * v[i];
    for (int x : u)
      if (x) {
        if (x < 0)
          for (int &y : u)
            y = -y;
        break;
      }
    return u;
  };
  for (auto &a : arms) {
    a.deps.assign(N, absent);
    a.three.resize(N);
    a.both.resize(N);
    int n;
    cin >> n;
    vector<int> raw(n);
    for (int &i : raw) {
      cin >> i >> a.deps[i];
    }
    for (int u : raw)
      for (int v : raw)
        for (int s : {1, -1}) {
          V w = add(names[u], names[v], s);
          M mask = a.deps[u] | a.deps[v];
          if (id.count(w)) {
            int i = id.at(w);
            a.three[i].push_back(mask);
            // The other correction must also be available.
            for (int t : {1, -1}) {
              V h = add(names[u], w, t);
              if (h != names[v] && id.count(h) && a.deps[id.at(h)] != absent)
                a.both[i].push_back(mask | a.deps[id.at(h)]);
            }
          }
          for (int z : raw)
            for (int t : {1, -1}) {
              auto it = id.find(add(w, names[z], t));
              if (it != id.end())
                a.three[it->second].push_back(mask | a.deps[z]);
            }
        }
    for (auto &r : a.three) {
      sort(r.begin(), r.end());
      r.erase(unique(r.begin(), r.end()), r.end());
    }
  }
  int best = 99, strong = 99;
  long long tests = 0, both = 0;
  for (int k = 0; k < P; k++) {
    int n, tail;
    cin >> tail >> n;
    vector<int> need(n);
    for (int &i : need)
      cin >> i;
    for (auto &a : arms) {
      int absentCount = 0;
      for (int i : need)
        if (a.deps[i] == absent && ++absentCount > 1)
          break;
      if (absentCount > 1)
        continue;
      for (int v : need) {
        if (!a.deps[v] || (absentCount && a.deps[v] != absent))
          continue;
        M rest = 0;
        for (int u : need)
          if (u != v)
            rest |= a.deps[u];
        if (tail + __builtin_popcountll(rest) <= 27)
          for (M w : a.three[v]) {
            tests++;
            best = min(best, tail + __builtin_popcountll(rest | w));
          }
        for (M w : a.both[v]) {
          both++;
          strong = min(strong, tail + __builtin_popcountll(rest | w));
        }
      }
    }
  }
  cout << best << " " << strong << " " << tests << " " << both << endl;
}
