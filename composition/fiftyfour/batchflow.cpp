// Necessary full-batch graph. May forget correlations only in the permissive
// direction.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Bits = bitset<4096>;
using Price = array<unsigned char, 4>;
int width, cap, allow, tail;
constexpr int fee[] = {0, 2, 3, 4, 4, 3, 2, 0};
constexpr int term[] = {768, 49, 3123};
int inc[8], idlePattern;
constexpr int all = (1 << 24) - 1;
int count(int x) { return __builtin_popcount(x); }
int idx(int x) { return __builtin_ctz(x); }
Price add(Price a, Price b) {
  for (int j = 0; j <= width; j++)
    a[j] += b[j];
  return a;
}
bool dom(Price a, Price b) {
  for (int j = 0; j <= width; j++)
    if (a[j] > b[j])
      return false;
  return true;
}
int needed(Price a) {
  int h = 0;
  for (int j = 0; j <= width; j++)
    h = max(h, int(a[j]) - (j == width ? 0 : j));
  return h;
}
struct Frontier {
  vector<Price> choices;
  void put(Price q) {
    for (auto v : choices)
      if (dom(v, q))
        return;
    for (int i = int(choices.size()) - 1; i >= 0; i--)
      if (dom(q, choices[i])) {
        choices[i] = choices.back();
        choices.pop_back();
      }
    choices.push_back(q);
  }
};
struct Arcs {
  Frontier low;
  vector<pair<int, Price>> arcs;
};
struct Expanded {
  Bits a;
  int least = 99;
  void push(int y, int fee) {
    a[y] = true;
    least = min(least, fee);
  }
};
struct Auto {
  int cnt[8][4096] = {};
  vector<int> local;
  vector<int> terms[4096];
  int future[4096] = {};
  void prep() {
    int n;
    cin >> n;
    assert(n > 0 && n < 32);
    local.resize(n);
    for (auto &m : local)
      cin >> m;
    for (int x = 0; x < 4096; x++) {
      for (int t : local)
        if (t & ~x) {
          future[x] |= t;
          terms[x].push_back(t);
        }
      for (int p = 0; p < 8; p++)
        cnt[p][x] = count(x & (future[x] | inc[7 - p]));
    }
  }
  template <typename Callback>
  void traverse(int p, int x, int pat, Callback emit) {
    auto &pending = terms[x];
    // Exactly the first three multiplicities can disappear.
    int u = 0, v = 0, z = 0;
    for (int a : pending) {
      z |= v & a;
      v |= u & a;
      u |= a;
    }
    Price q = {static_cast<unsigned char>(cnt[p][x])};
    auto rec = [&](auto &call, int pos, int y, int r, int events, int one,
                   int two, int once, int twice, int thrice, int used) -> void {
      if (pos >= width || pos >= 3) {
        emit(y, q);
        return;
      }
      int event = events % 5;
      if (event < 3) {
        y |= term[event];
        r |= 1 << event;
      }
      q[pos + 1] = count(y & (once | inc[7 - r]));
      call(call, pos + 1, y, r, events / 5, one, two, once, twice, thrice,
           used);
      if (event != 3)
        return;
      for (int j = 0; j < int(pending.size()); j++)
        if (!((used >> j) & 1)) {
          int t = pending[j];
          // Remove this occurrence. Only the first multiplicity is
          // needed after the third removal.
          int w = (once & ~t) | twice;
          int a = (twice & ~t) | thrice;
          int b = thrice;
          // When a bit had >3 writers retaining three here matters
          // only at the third removal, handled by the original count.
          if (one >= 0 && two >= 0) {
            w = 0;
            for (int i = 0; i < int(pending.size()); i++)
              if (i != one && i != two && i != j)
                w |= pending[i];
          }
          q[pos + 1] = count((y | t) & (w | inc[7 - r]));
          call(call, pos + 1, y | t, r, events / 5, j, one, w, a, b,
               used | (1 << j));
        }
    };
    rec(rec, 0, x, p, pat, -1, -1, u, v, z, 0);
  }
  unordered_map<unsigned, vector<pair<int, int>>> memo;
  const auto &move(int p, int x) {
    unsigned key = p * 4096 + x;
    auto [it, ok] = memo.try_emplace(key);
    if (ok) {
      vector<int> seen;
      static int best[4096];
      traverse(p, x, idlePattern, [&](int y, Price q) {
        if (y == x)
          return;
        int h = needed(q);
        if (!best[y]) {
          seen.push_back(y);
          best[y] = h + 1;
        } else
          best[y] = min(best[y], h + 1);
      });
      for (int y : seen) {
        it->second.push_back({y, best[y] - 1});
        best[y] = 0;
      }
    }
    return it->second;
  }
  struct Domain {
    Expanded v;
    vector<int> masks;
    int p;
    unordered_map<int, Arcs> acts;
  };
  unordered_map<Bits, int> ids;
  vector<Domain> allsets;
  unordered_map<int, int> closures;
  int id(Bits b) {
    auto [it, ok] = ids.try_emplace(b, ids.size());
    return it->second;
  }
  int close(int p, int avail, Bits a) {
    assert(avail >= 0 && avail < 16);
    int key = 256 * id(a) + p * 16 + avail;
    auto test = closures.find(key);
    if (test != closures.end())
      return test->second;
    Domain d;
    d.p = p;
    for (int i = a._Find_first(); i < 4096; i = a._Find_next(i))
      if (cnt[p][i] <= avail) {
        d.v.push(i, cnt[p][i]);
        d.masks.push_back(i);
      }
    for (int j = 0; j < int(d.masks.size()); j++) {
      int x = d.masks[j];
      for (auto [y, h] : move(p, x))
        if (h <= avail && !d.v.a[y]) {
          d.v.push(y, cnt[p][y]);
          d.masks.push_back(y);
        }
    }
    auto [it, ok] =
        closures.try_emplace(256 * id(d.v.a) + p * 16 + avail, allsets.size());
    if (ok)
      allsets.push_back(std::move(d));
    int tag = it->second;
    closures[key] = tag;
    return tag;
  }
  Arcs &steps(int tag, int code) {
    Domain &d = allsets[tag];
    auto [it, ok] = d.acts.try_emplace(code);
    auto &A = it->second;
    if (ok) {
      static Frontier tmp[4096];
      vector<int> seen;
      for (int x : d.masks)
        traverse(d.p, x, code, [&](int y, Price q) {
          if (tmp[y].choices.empty())
            seen.push_back(y);
          tmp[y].put(q);
        });
      for (int y : seen) {
        for (auto q : tmp[y].choices) {
          A.arcs.emplace_back(y, q);
          A.low.put(q);
        }
        tmp[y].choices.clear();
      }
    }
    return A;
  }
};
Auto engine[2];
struct Call {
  int touch, extra, other, vertices;
};
vector<Call> events;
struct Action {
  int touch, single, partner, vertices;
  array<int, 4> I;
  int n;
  vector<array<int, 4>> pats;
};
vector<Action> acts;

void generate(int set, int partners, int single, int vert, vector<int> &seq) {
  if (seq.size()) {
    Action a = {};
    a.touch = set;
    a.single = single;
    a.partner = partners;
    a.vertices = vert;
    for (int z = vert; z; z &= z - 1)
      a.I[a.n++] = idx(z);
    int k = seq.size();
    vector<int> order = seq;
    while (int(order.size()) < width)
      order.push_back(-1);
    sort(order.begin(), order.end());
    do {
      int reps = 1;
      for (int j = k; j < width; j++)
        reps *= a.n;
      for (int m = 0; m < reps; m++) {
        array<int, 4> code = {};
        int z = m;
        for (int s : order) {
          int j = -1;
          if (s < 0) {
            j = z % a.n;
            z /= a.n;
          }
          for (int v = 0; v < a.n; v++) {
            int f = s < 0 ? 0 : ((events[s].touch >> (3 * a.I[v])) & 7);
            int t = f ? idx(f) : (j == v ? 3 : 4);
            code[v] = 5 * code[v] + t;
          }
        }
        a.pats.push_back(code);
      }
    } while (next_permutation(order.begin(), order.end()));
    acts.push_back(std::move(a));
  }
  if (int(seq.size()) == width)
    return;
  for (int j = 0; j < int(events.size()); j++) {
    auto [u, h, t, v] = events[j];
    if ((set & u) || (set && !(vert & v)))
      continue;
    seq.push_back(j);
    generate(set | u, partners | t, single | h, vert | v, seq);
    seq.pop_back();
  }
}
using State = array<Bits, 8>;
int pairmask[12];
int remaining(int s) {
  int l = 0;
  for (int g : pairmask)
    l += (s & g) != g;
  return l;
}
// Necessary end charges. At most five calls remain at the start of this suffix.
// For a known number of outstanding local terms, every unseen bit forces
// every local term containing it to remain. Bound both sides of each mark.
struct Last {
  int used, pre, post;
};
vector<Last> late[2][8][4];
void tails() {
  for (int s = 0; s < 2; s++)
    for (int p = 0; p < 8; p++)
      for (int c = 0; c <= 3; c++) {
        vector<Last> &U = late[s][p][c];
        if (p >> c & 1)
          continue;
        auto &A = engine[s];
        for (int x = 0; x < 4096; x++)
          if (!(inc[p] & ~x) && A.terms[x].size() <= 5) {
            int h = A.cnt[p][x], j = h;
            if (c < 3)
              j = count((x | term[c]) & (A.future[x] | inc[7 - p - (1 << c)]));
            int k = A.terms[x].size();
            bool dominated = false;
            for (auto z : U)
              if (z.used <= k && z.pre <= h && z.post <= j) {
                dominated = true;
                break;
              }
            if (!dominated)
              U.push_back({k, h, j});
          }
      }
}
unordered_map<unsigned, bool> complete;
bool endok(int x, int b, int len) {
  int L = len - remaining(x) - (allow - b);
  if (L < 0 || b > allow || len - L > 24 - count(x))
    return false;
  if (!len)
    return x == all && b == allow;
  unsigned key = x | (unsigned(b) << 24) | (unsigned(len) << 28);
  auto [it, ok] = complete.try_emplace(key, false);
  if (!ok)
    return it->second;
  int pre;
  // Slots left in the penultimate batch or the last partial group.
  int r = tail - width;
  pre = cap + width - (len > r ? len - r : len);
  int post = cap + width - (len - 1 > r ? len - 1 - r : len - 1);
  auto test = [&](int mask) {
    auto rec = [&](auto &call, int i, int rest, int a, int d) -> bool {
      if (i == 8)
        return true;
      int k = mask >> (3 * i) & 7;
      for (auto z : late[i / 4][x >> (3 * i) & 7][k ? idx(k) : 3]) {
        if (z.used <= rest && z.pre <= a && z.post <= d &&
            call(call, i + 1, rest - z.used, a - z.pre, d - z.post))
          return true;
      }
      return false;
    };
    return rec(rec, 0, L, pre, mask ? post : 100);
  };
  if (L && test(0) && endok(x, b, len - 1))
    return complete[key] = true;
  for (auto e : events)
    if (!(x & e.touch)) {
      if (test(e.touch) && endok(x | e.touch, b + count(e.other & ~x), len - 1))
        return complete[key] = true;
    }
  return false;
}

int feeSum(int s) {
  int v = 0;
  for (int i = 0; i < 8; i++)
    v += fee[(s >> (3 * i)) & 7];
  return v;
}
long long attempts, arrivals;
bool advance(int x, int b, State &S,
             vector<unordered_map<int, State>> &levels) {
  if (remaining(x) + allow - b <= tail && endok(x, b, tail))
    return true;
  int base = feeSum(x);
  int D[8], V[8], total = 0;
  for (int i = 0; i < 8; i++) {
    int p = (x >> (3 * i)) & 7;
    auto &A = engine[i / 4];
    D[i] = A.close(p, cap - base + fee[p], S[i]);
    V[i] = A.allsets[D[i]].v.least;
    total += V[i];
  }
  if (total > cap)
    return false;
  for (auto &a : acts)
    if (!(x & a.touch)) {
      int b2 = b + count(a.partner & ~x);
      if (b2 > allow)
        continue;
      int y = x | a.touch;
      if (remaining(y) + allow - b2 > 24 - count(y) || feeSum(y) > cap)
        continue;
      int others = total;
      for (int i = 0; i < a.n; i++)
        others -= V[a.I[i]];
      for (auto pat : a.pats) {
        ++attempts;
        Arcs *L[4];
        Frontier pref[5], suf[5];
        pref[0].put({});
        bool ok = true;
        for (int i = 0; i < a.n; i++) {
          int j = a.I[i];
          auto &A = engine[j / 4];
          L[i] = &A.steps(D[j], pat[i]);
          for (auto t : pref[i].choices)
            for (auto u : L[i]->low.choices) {
              auto w = add(t, u);
              if (needed(w) + others <= cap)
                pref[i + 1].put(w);
            }
          if (pref[i + 1].choices.empty()) {
            ok = false;
            break;
          }
        }
        if (!ok)
          continue;
        ++arrivals;
        int extra = -1;
        for (auto t : pref[a.n].choices)
          extra = max(extra, cap - others - needed(t));
        assert(extra >= 0);
        State &T = levels[count(y)][y | (b2 << 24)];
        suf[a.n].put({});
        for (int i = a.n - 1; i >= 0; i--) {
          for (auto t : suf[i + 1].choices)
            for (auto u : L[i]->low.choices)
              suf[i].put(add(t, u));
          int j = a.I[i];
          for (auto &[z, v] : L[i]->arcs)
            if (!T[j][z]) {
              for (auto l : pref[i].choices)
                for (auto r : suf[i + 1].choices)
                  if (needed(add(add(v, l), r)) + others <= cap)
                    T[j][z] = 1;
            }
        }
        for (int i = 0; i < 8; i++)
          if (!(a.vertices >> i & 1)) {
            auto &Q = engine[i / 4];
            auto &u = Q.allsets[D[i]];
            for (int z : u.masks)
              if (Q.cnt[u.p][z] <= V[i] + extra)
                T[i][z] = 1;
          }
      }
    }
  return false;
}
int main() {
  cin >> width;
  assert(width == 2 || width == 3);
  for (int j = 0; j < width; j++)
    idlePattern = 5 * idlePattern + 3;
  for (int p = 0; p < 8; p++)
    for (int j = 0; j < 3; j++)
      if (p >> j & 1)
        inc[p] |= term[j];
  engine[0].prep();
  engine[1].prep();
  for (int e = 0; e < 12; e++) {
    int i, j, c;
    cin >> i >> j >> c;
    int u = 1 << (3 * i + c), v = 1 << (3 * j + c);
    pairmask[e] = u | v;
    events.push_back({u | v, 0, 0, (1 << i) | (1 << j)});
    events.push_back({u, u, v, 1 << i});
    events.push_back({v, v, u, 1 << j});
  }
  vector<int> seq;
  generate(0, 0, 0, 0, seq);
  sort(acts.begin(), acts.end(), [](auto &a, auto &b) {
    return tie(a.touch, a.single) < tie(b.touch, b.single);
  });
  acts.erase(unique(acts.begin(), acts.end(),
                    [](auto &a, auto &b) {
                      return a.touch == b.touch && a.single == b.single;
                    }),
             acts.end());
  tails();
  while (cin >> cap >> allow >> tail) {
    complete.clear();
    cap -= width;
    attempts = arrivals = 0;
    long long processed = 0;
    bool ok = false;
    vector<unordered_map<int, State>> levels(25);
    for (Bits &b : levels[0][0])
      b[0] = 1;
    for (auto &row : levels) {
      for (auto &[s, U] : row) {
        processed++;
        if (advance(s & all, s >> 24, U, levels)) {
          ok = true;
          break;
        }
      }
      if (ok)
        break;
      row.clear();
    }
    cout << width << " " << cap + width << " " << allow << " " << tail << " "
         << ok << " " << processed << " " << attempts << " " << arrivals << " "
         << engine[0].allsets.size() << " " << engine[1].allsets.size() << endl;
  }
}
