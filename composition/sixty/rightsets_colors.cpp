// Pin only named classes. Every tentative merge closes all common letters.
// Extra unreported colors are charged even when the 128-color trial fails.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <random>
#include <utility>
#include <vector>
using namespace std;

constexpr int MAX = 4129, N = 512;
int n, id[MAX], edge[MAX][32], parent[MAX], color[MAX], code[N], width[MAX],
    hint[MAX], votes[MAX], degree[MAX], incoming[MAX];
int findP(int i) {
  while (i != parent[i])
    i = parent[i];
  return i;
}
using ii = pair<int, int>;
int changes[MAX * 64], *place[MAX * 64], nn;
void setp(int &ref, int v) {
  assert(nn < MAX * 64);
  changes[nn] = ref;
  place[nn++] = &ref;
  ref = v;
}
void undo(int t) {
  while (nn > t) {
    --nn;
    *place[nn] = changes[nn];
  }
}
vector<ii> todo;

bool force(int x, int y) {
  todo.clear();
  todo.emplace_back(x, y);
  while (!todo.empty()) {
    auto [a, b] = todo.back();
    todo.pop_back();
    a = findP(a);
    b = findP(b);
    if (a == b)
      continue;
    if (color[a] >= 0 && color[b] >= 0)
      return false;
    if (color[b] >= 0 || (color[a] < 0 && popcount(unsigned(width[a])) <
                                              popcount(unsigned(width[b]))))
      swap(a, b);
    setp(parent[b], a);
    unsigned v = width[b];
    while (v) {
      int l = countr_zero(v);
      v &= v - 1;
      if (width[a] >> l & 1) {
        int u = findP(edge[a][l]), w = findP(edge[b][l]);
        if (u == w)
          continue;
        if (color[u] >= 0 && color[w] >= 0)
          return false;
        todo.emplace_back(u, w);
      } else
        setp(edge[a][l], edge[b][l]);
    }
    setp(width[a], width[a] | width[b]);
    if (votes[b] > votes[a]) {
      setp(votes[a], votes[b]);
      setp(hint[a], hint[b]);
    }
  }
  return true;
}

vector<int> border() {
  vector<int> G;
  fill_n(incoming, n, 0);
  fill_n(degree, n, 0);
  for (int i = 0; i < n; ++i)
    if (parent[i] == i) {
      unsigned v = width[i];
      while (v) {
        int l = countr_zero(v);
        v &= v - 1;
        int a = findP(edge[i][l]);
        incoming[a]++;
        degree[i] += color[a] >= 0;
      }
      if (color[i] < 0 && degree[i])
        G.push_back(i);
    }
  return G;
}

struct Result {
  int used = 1000, pending = 0;
  vector<ii> trace;
};
Result trial(int mode) {
  mt19937 rng(mode + 1234);
  int colors = 0;
  for (int j = 0; j < N; j++)
    colors += code[j] >= 0;
  Result result;
  for (;;) {
    vector<int> G = border();
    if (G.empty()) {
      result.used = colors + 1;
      return result;
    }
    int x = -1, best = -1000000;
    for (int a : G) {
      int merit = 0;
      switch (mode % 6) {
      case 0:
        merit = votes[a] * 10000 + incoming[a] * 100;
        break;
      case 1:
        merit = votes[a] * 10000 + degree[a] * 100;
        break;
      case 2:
        merit = votes[a] * 10000;
        break;
      case 3:
        merit = incoming[a] * 100 + degree[a] * 100;
        break;
      case 4:
        merit = votes[a] * 10000 - popcount(unsigned(width[a])) * 100;
        break;
      case 5:
        merit = degree[a] * 100 + votes[a] * 100;
        break;
      }
      if (mode > 0)
        merit += rng() % (mode < 6 ? 100 : 350);
      if (merit > best) {
        best = merit;
        x = a;
      }
    }
    int j = hint[x];
    if (j < 0 || !force(x, code[j])) {
      undo(0);
      j = -1;
      int win = -10000000;
      for (int k = 0; k < N; k++)
        if (code[k] >= 0) {
          if (force(x, code[k])) {
            int weight = 0;
            if (mode / 6 % 4 == 0) {
              j = k;
              break;
            }
            if (mode / 6 % 4 == 1)
              weight = nn;
            if (mode / 6 % 4 == 2)
              weight = -nn;
            if (mode / 6 % 4 == 3)
              weight = 8 * popcount(unsigned(width[code[k]]));
            weight += rng() % 24;
            if (weight > win) {
              j = k;
              win = weight;
            }
          }
          undo(0);
        }
      if (j >= 0 && nn == 0) {
        bool ok = force(x, code[j]);
        assert(ok);
      }
      if (j < 0) {
        j = find(code, code + N, -1) - code;
        if (j >= N - 1)
          return result;
        if (colors == 127)
          result.pending = G.size();
        code[j] = x;
        color[x] = j;
        colors++;
      }
    }
    result.trace.emplace_back(id[x], j);
    nn = 0;
  }
}

int main() {
  int tries;
  while (cin >> n >> tries) {
    fill_n(code, N, -1);
    map<int, int> letters;
    for (int i = 0; i < n; ++i) {
      parent[i] = i;
      width[i] = 0;
      hint[i] = -1;
      votes[i] = 0;
      int z;
      cin >> id[i] >> color[i] >> z;
      if (color[i] >= 0)
        code[color[i]] = i;
      while (z--) {
        int j, k;
        cin >> j >> k;
        if (k > votes[i]) {
          hint[i] = j;
          votes[i] = k;
        }
      }
      cin >> z;
      while (z--) {
        int j, k;
        cin >> j >> k;
        if (!letters.count(j))
          letters[j] = letters.size();
        int l = letters[j];
        assert(l < 31);
        width[i] |= 1 << l;
        edge[i][l] = k;
      }
    }
    auto start = border();
    cout << start.size();
    vector<ii> refused;
    for (int x : start)
      if (hint[x] >= 0) {
        if (!force(x, code[hint[x]]))
          refused.emplace_back(id[x], hint[x]);
        undo(0);
      }
    cout << " " << refused.size();
    for (auto [x, j] : refused)
      cout << " " << x << " " << j;
    vector<int> cp(parent, parent + n), co(color, color + n),
        cd(code, code + N), cw(width, width + n), cv(votes, votes + n),
        ch(hint, hint + n);
    vector<array<int, 32>> ce(n);
    for (int i = 0; i < n; i++)
      copy_n(edge[i], 32, ce[i].begin());
    Result record;
    for (int mode = 0; mode < tries; ++mode) {
      copy(cp.begin(), cp.end(), parent);
      copy(co.begin(), co.end(), color);
      copy(cd.begin(), cd.end(), code);
      copy(cw.begin(), cw.end(), width);
      copy(cv.begin(), cv.end(), votes);
      copy(ch.begin(), ch.end(), hint);
      for (int i = 0; i < n; i++)
        copy(ce[i].begin(), ce[i].end(), edge[i]);
      auto v = trial(mode);
      cout << " " << v.used << " " << v.pending;
      if (v.used < record.used)
        record = v;
    }
    cout << " " << record.trace.size();
    for (auto [x, j] : record.trace)
      cout << " " << x << " " << j;
    cout << endl;
  }
}
