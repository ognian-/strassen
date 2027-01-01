#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <queue>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
using B = unsigned long long;
using Row = array<int, 32>;
struct State {
  Row x;
  int u, v, cost, parent;
  vector<int> path;
};
int root[32], moves[32], bound;
B star[32], script[32][4];
bool canPay(B mask, int x, int y) {
  int allowed = bound - 32 - 2 * ((x < 16) + (y < 16));
  for (int i = 0; i < moves[x]; ++i)
    for (int j = 0; j < moves[y]; ++j)
      if (popcount(mask ^ script[x][i] ^ script[y][j]) <= allowed)
        return true;
  return false;
}
bool affordable(Row const &w, int s) {
  B mask = 0;
  for (int k = 0; k < s; ++k)
    mask ^= star[root[w[k]]];
  int x = root[w[s]], y = root[w[s + 1]];
  return canPay(mask, x, y);
}
B key(Row const &w, int u, int v) {
  int m = min(u, v), n = max(u, v);
  B z = 0;
  for (int j = 0; j < m; ++j)
    z |= 1ULL << w[j];
  // Include whichever of the two distinguished labels comes first.
  for (int j = m; j < n; ++j)
    z |= 1ULL << (32 + w[j]);
  return z;
}
bool reach(int a, int b, int lim, int ceiling) {
  vector<State> states;
  unordered_set<B> marked;
  priority_queue<pair<int, int>> open;
  auto put = [&](Row const &w, int cost, int parent, vector<int> const &path) {
    int u = find(w.begin(), w.end(), a) - w.begin();
    int v = find(w.begin(), w.end(), b) - w.begin();
    if (!marked.insert(key(w, u, v)).second)
      return;
    int score = abs(u - b) + abs(v - a);
    open.push({-score * 128 - cost, -int(states.size())});
    states.push_back({w, u, v, cost, parent, path});
  };
  Row w{};
  for (int t = 0; t < 32; ++t)
    w[t] = t;
  put(w, 0, -1, {});
  int last = -1, expanded = 0;
  while (!open.empty() && expanded < ceiling) {
    int id = -open.top().second;
    open.pop();
    State const cur = states[id];
    ++expanded;
    if (cur.u == b && cur.v == a && cur.cost == 0) {
      last = id;
      break;
    }
    for (int pos : {cur.u, cur.v})
      for (int d : {-1, 1}) {
        int f = pos + d;
        if (f < 0 || f >= 32)
          continue;
        int t = min(pos, f);
        if (f == cur.u || f == cur.v) {
          if (pos > f || !affordable(cur.x, t))
            continue;
          w = cur.x;
          swap(w[pos], w[f]);
          put(w, cur.cost, id, {t});
          continue;
        }
        for (int q = f; q >= 0 && q < 32 && q != cur.u && q != cur.v; q += d) {
          int c = cur.cost + abs(q - f);
          if (c > lim)
            break;
          w = cur.x;
          vector<int> path;
          auto step = [&](int i) {
            if (!affordable(w, i))
              return false;
            swap(w[i], w[i + 1]);
            path.push_back(i);
            return true;
          };
          bool ok = true;
          for (int r = q; r != f; r -= d)
            if (!step(min(r, r - d))) {
              ok = false;
              break;
            }
          if (!ok || !step(t))
            continue;
          int r = pos;
          while (r - d >= 0 && r - d < 32 && r - d != cur.u && r - d != cur.v &&
                 d * (w[r - d] - w[r]) > 0) {
            if (!step(min(r, r - d))) {
              ok = false;
              break;
            }
            --c;
            r -= d;
          }
          assert(c >= 0);
          if (ok)
            put(w, c, id, path);
        }
      }
  }
  assert(last >= 0);
  cout << expanded << " " << states.size();
  if (last >= 0) {
    vector<int> ids;
    for (int k = last; k > 0; k = states[k].parent)
      ids.push_back(k);
    reverse(ids.begin(), ids.end());
    for (int k : ids)
      for (int j : states[k].path)
        cout << " " << j;
  }
  cout << endl;
  return last >= 0;
}

using Word = unsigned;
// Charge isolated compulsory crossings and then one marked order.
struct Single {
  static constexpr int limit = 5;
  int x, y;
  Word other, background, needed;
  unordered_map<Word, int> idx;
  vector<pair<int, int>> links[limit + 1];
  vector<int> par;
  int first[32];
  int id(Word w) {
    auto [it, newVertex] = idx.emplace(w, par.size());
    if (newVertex)
      par.push_back(par.size());
    return it->second;
  }
  int findroot(int i) { return i == par[i] ? i : par[i] = findroot(par[i]); }
  void visit(Word left, Word A, B cut, int absent, int cost) {
    if (left && absent + cost <= limit) {
      Word bit = left & -left;
      visit(left ^ bit, A | bit, cut ^ star[root[countr_zero(bit)]], absent,
            cost + absent);
      visit(left ^ bit, A, cut, absent + 1, cost);
      return;
    }
    for (int h = 0; h < 2; ++h) {
      Word S = h ? A | other : A;
      B prefix = h ? cut ^ star[root[y]] : cut;
      int i = id(S);
      for (Word U = (background | other) & ~S; U; U &= U - 1) {
        Word bit = U & -U;
        int t = countr_zero(bit);
        int e = cost + (t == y ? 0 : popcount(background & ~A & (bit - 1)));
        if (e > limit || !canPay(prefix, root[x], root[t]))
          continue;
        first[t] = min(first[t], e);
        links[e].push_back({i, id(S | bit)});
      }
    }
  }
  void run(int a, int b) {
    x = a;
    y = b;
    other = 1u << y;
    background = ~((1u << x) | other);
    Word src = (1u << x) - 1;
    Word dest = ((other - 1) & ~(1u << x)) | (x < y ? other : 0);
    needed = src ^ dest;
    fill(begin(first), end(first), limit + 1);
    visit(background, 0, 0, 0, 0);
    int isolated = 0;
    for (Word R = needed; R; R &= R - 1)
      isolated = max(isolated, first[countr_zero(R)]);
    int u = id(src), v = id(dest);
    for (int cap = 0; cap <= limit; ++cap) {
      for (auto [i, j] : links[cap])
        par[findroot(i)] = findroot(j);
      if (findroot(u) == findroot(v)) {
        cout << x << " " << y << " " << isolated << " " << cap << " "
             << par.size() << endl;
        return;
      }
    }
    assert(false);
  }
};
// Project both marked events, granting free moves within intervals.
struct Two {
  int a, b;
  Word X, Y, background;
  B goal;
  B cut(Word U) {
    B r = 0;
    while (U) {
      r ^= star[root[countr_zero(U)]];
      U &= U - 1;
    }
    return r;
  }
  B pack(Word u, Word v) { return (B(v) << 32) | u; }
  void closure(int limit) {
    unordered_set<B> seen;
    vector<pair<B, int>> queue;
    auto add = [&](Word u, Word v, int c) {
      B z = pack(u, v);
      if (seen.insert(z).second)
        queue.push_back({z, c});
    };
    add(X - 1, Y - 1, 0);
    for (size_t k = 0; k < queue.size(); ++k) {
      auto [z, current] = queue[k];
      assert(z != goal);
      for (int rev = 0; rev < 2; ++rev) {
        Word U = rev ? Word(z >> 32) : Word(z);
        Word V = rev ? Word(z) : Word(z >> 32);
        Word other = rev ? X : Y;
        bool early = !(U & other);
        Word left = background & (early ? U : U & ~V),
             right = background & (early ? V & ~U : ~U);
        int x = root[rev ? b : a], y = root[rev ? a : b];
        B S = cut(U);
        if (early && !right && canPay(S, x, y))
          add(Word(z) ^ Y, Word(z >> 32) ^ X, current);
        for (int dir = 0; dir < 2; ++dir) {
          Word A = dir ? left : right;
          int cost = current;
          while (A && cost <= limit) {
            Word t = dir ? (1u << (31 - countl_zero(A))) : A & -A;
            int p = root[countr_zero(t)];
            if (canPay(dir ? S ^ star[p] : S, x, p)) {
              int next = cost - (dir ? popcount(right & (t - 1))
                                     : popcount(left & ~(t - 1)));
              assert(next >= 0);
              if (rev)
                add(V, U ^ t, next);
              else
                add(U ^ t, V, next);
            }
            A ^= t;
            ++cost;
          }
        }
      }
    }

    vector<int> histogram(limit + 1);
    for (auto [z, c] : queue)
      ++histogram[c];
    cout << queue.size();
    for (int v : histogram)
      cout << " " << v;
    cout << endl;
  }
  void run(int x, int y, int k) {
    a = x;
    b = y;
    X = 1u << a;
    Y = 1u << b;
    background = ~(X | Y);
    goal = pack((Y - 1) ^ X ^ Y, X - 1);
    closure(k - 1);
  }
};
int main() {
  for (int &i : root)
    cin >> i;
  for (int i = 0; i < 32; ++i) {
    cin >> star[i] >> moves[i];
    for (int j = 0; j < moves[i]; ++j)
      cin >> script[i][j];
  }
  int a, b;
  int k, rev, peak;
  while (cin >> a >> b >> bound >> k >> rev >> peak) {
    Single().run(a, b);
    Single().run(b, a);
    if (rev)
      swap(root[a], root[b]);
    reach(a, b, k, 10000);
    if (!rev)
      swap(root[a], root[b]);
    Two().run(a, b, peak);
    swap(root[a], root[b]);
  }
}