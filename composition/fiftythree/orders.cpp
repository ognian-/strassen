// Word cliques and their inter-clique incidence matrices.
// A rule adds all edges between two lower neighbors of a common pivot.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>

using namespace std;
using Row = uint32_t;
using Mask = unsigned __int128;
constexpr int W = 16, H = 20, M = 54;
constexpr Mask LEFT = (Mask(1) << M) - 1, RIGHT = LEFT << M;
Mask ALL = LEFT;
int n[W], mark, rank9;
Row full[W], bits[H];
Mask lessThan[W][W], diff[W][W][W];
struct Graph {
  Row r[W][W][H]{};
  int missing[W][W]{};
  Row pending = 0;
  int holes = 0;
  void add(int i, int j, int a, Row y) {
    Row fresh = y & ~r[i][j][a];
    if (!fresh)
      return;
    r[i][j][a] |= fresh;
    int k = popcount(fresh);
    missing[i][j] -= k;
    missing[j][i] -= k;
    holes -= k;
    pending |= bits[i] | bits[j];
    for (; fresh; fresh &= fresh - 1)
      r[j][i][countr_zero(fresh)] |= bits[a];
  }
  bool compose(int i, int j, int k, bool update) {
    // Connect i to k through j. Use the same rule for marking
    // a violation, with no updates, once the graph is saturated.
    if (!missing[i][k] || missing[i][j] == n[i] * n[j] ||
        missing[k][j] == n[k] * n[j])
      return false;
    for (int a = 0; a < n[i]; a++) {
      Row x = r[i][j][a];
      Row wanted = full[k] ^ r[i][k][a];
      if (!x || !wanted)
        continue;
      Row z = 0;
      if (!missing[j][k]) {
        if (!update)
          return true;
        z = wanted;
      } else if (popcount(x) < popcount(wanted)) {
        while (x) {
          z |= r[j][k][countr_zero(x)];
          if ((z & wanted) == wanted)
            break;
          x &= x - 1;
        }
      } else {
        for (Row y = wanted; y; y &= y - 1) {
          int b = countr_zero(y);
          if (r[k][j][b] & x) {
            if (!update)
              return true;
            z |= bits[b];
          }
        }
      }
      if ((z & wanted) != 0) {
        if (!update)
          return true;
        add(i, k, a, z & wanted);
      }
    }
    return false;
  }
  bool prefix(int i, int j, bool update, int which = 1) {
    if (!missing[i][j] || missing[i][j] == n[i] * n[j])
      return false;
    for (int a = 0; a < n[i]; a++) {
      Row x = r[i][j][a];
      if (x == 0 || x == full[j])
        continue;
      Row h = x;
      if (which & 1)
        h |= (Row(1) << bit_width(x)) - 1;
      if (which & 2) {
        Row v = x & ~bits[rank9];
        h |= bits[rank9] | ((Row(1) << bit_width(v)) - 1);
      }
      if (h != x) {
        if (!update)
          return true;
        add(i, j, a, h);
      }
    }
    return false;
  }
  void close(Mask labels) {
    pending = (1 << W) - 1;
    while (pending && holes) {
      int j = countr_zero(pending);
      pending ^= bits[j];
      for (int i = 0; i < W; i++)
        if (i != j && (lessThan[i][j] & labels))
          prefix(i, j, true,
                 j == mark ? (int(bool(lessThan[i][j] & labels & LEFT)) +
                              2 * int(bool(lessThan[i][j] & labels & RIGHT)))
                           : 1);
      for (int i = 0; i < W; i++)
        if (i != j && (lessThan[i][j] & labels))
          for (int k = i + 1; k < W; k++)
            if (k != j && (diff[i][j][k] & labels))
              compose(i, j, k, true);
    }
    pending = 0;
  }
  Mask violations(Mask optional) {
    Mask v = 0;
    if (holes)
      for (int j = 0; j < W; j++) {
        for (int i = 0; i < W; i++)
          if (i != j && (lessThan[i][j] & optional & ~v)) {
            if (j == mark) {
              if (prefix(i, j, false, 1))
                v |= lessThan[i][j] & LEFT;
              if (prefix(i, j, false, 2))
                v |= lessThan[i][j] & RIGHT;
            } else if (prefix(i, j, false))
              v |= lessThan[i][j];
            for (int k = i + 1; k < W; k++)
              if (k != j && (diff[i][j][k] & optional & ~v) &&
                  compose(i, j, k, false))
                v |= diff[i][j][k];
          }
      }
    return v & optional;
  }
};
Graph initial;
// Distinct graph comparison uses every physical adjacency bit.
int sizeOf(Mask v) {
  return popcount(uint64_t(v)) + popcount(uint64_t(v >> 64));
}
Mask little(Mask v) { return v & -v; }
void print(Mask v) {
  cout << ' ' << uint64_t(v & LEFT) << ' ' << uint64_t(v >> M);
}
struct Compare {
  bool operator()(const Graph &a, const Graph &b) const {
    if (a.holes != b.holes)
      return a.holes > b.holes;
    for (int i = 0; i < W; i++)
      for (int j = 0; j < W; j++)
        for (int z = 0; z < n[i]; z++)
          if (a.r[i][j][z] != b.r[i][j][z])
            return a.r[i][j][z] < b.r[i][j][z];
    return false;
  }
};
struct Entry {
  Mask labels, stable;
  int holes, id;
  bool done = false;
  uint64_t counts[109]{};
};
map<Graph, Entry, Compare> indexG;
using Ref = Entry *;
vector<Ref> known;
uint64_t attempts = 0, steps = 0;
Ref send(Mask a) {
  Graph g = initial;
  if (a)
    g.close(a);
  attempts++;
  auto [it, newG] = indexG.try_emplace(g);
  Entry &d = it->second;
  if (newG) {
    d = {a, ALL ^ g.violations(ALL), g.holes, int(known.size())};
    known.push_back(&d);
    assert((a & ~d.stable) == 0);
  } else if (sizeOf(d.labels) > sizeOf(a))
    d.labels = a;
  return &d;
}
vector<Mask> deficits(Entry *d) {
  vector<Mask> F;
  for (auto h : known)
    if (h != d && h->holes >= d->holes) {
      Mask z = d->stable & ~h->stable;
      assert(z);
      F.push_back(z);
    }
  sort(F.begin(), F.end(), [](Mask x, Mask y) {
    return sizeOf(x) != sizeOf(y) ? sizeOf(x) < sizeOf(y) : x < y;
  });
  vector<Mask> R;
  for (auto b : F) {
    bool keep = true;
    for (auto a : R)
      if ((a & b) == a) {
        keep = false;
        break;
      }
    if (keep)
      R.push_back(b);
  }
  return R;
}
struct Partition {
  Ref cand;
  vector<Mask> F;
  bool novel = false;
  int found = 0;
  bool search(Mask prefix, Mask rem, int s) {
    ++steps;
    // Every chosen order has a private condition. Losing the last
    // private condition is irreversible on adding labels.
    Mask privateBits = 0, choice = 0;
    int least = 120;
    for (Mask z : F) {
      Mask v = z & prefix;
      if (v) {
        if (little(v) == v)
          privateBits |= v;
        continue;
      }
      Mask b = z & rem;
      if (!b)
        return true;
      if (sizeOf(b) < least) {
        least = sizeOf(b);
        choice = b;
      }
    }
    if (privateBits != prefix)
      return true;
    if (!choice) {
      if (s >= 3) {
        auto r = send(prefix);
        if (r != cand) {
          assert(r->holes > cand->holes);
          novel = true;
          return ++found < 12;
        }
      }
      ++cand->counts[s];
      return true;
    }
    for (; choice; choice &= choice - 1) {
      Mask x = little(choice);
      rem ^= x;
      if (!search(prefix | x, rem, s + 1))
        return false;
    }
    return true;
  }
  bool solve() {
    fill(cand->counts, cand->counts + 109, 0);
    search(0, cand->stable, 0);
    cand->done = !novel;
    return cand->done;
  }
};
void solve() {
  send(0);
  for (Mask u = ALL; u; u &= u - 1) {
    auto a = little(u);
    send(a);
    for (Mask v = u ^ a; v; v &= v - 1)
      send(a | little(v));
  }
  send(ALL);
  cout << "-1 0 0 " << known.size() << " " << attempts << " 0\n";
  for (int round = 0;; round++) {
    int good = 0, bad = 0;
    vector<Ref> L = known;
    sort(L.begin(), L.end(), [](Ref a, Ref b) {
      return a->holes == b->holes ? a->id < b->id : a->holes > b->holes;
    });
    for (auto h : L)
      if (!h->done) {
        Partition p{h, deficits(h)};
        if (p.solve())
          good++;
        else
          bad++;
      }
    cout << -round - 2 << ' ' << good << ' ' << bad << ' ' << known.size()
         << ' ' << attempts << ' ' << steps << '\n';
    if (!bad)
      break;
  }
  for (auto &b : indexG) {
    const Graph &g = b.first;
    Entry &h = b.second;
    cout << g.holes;
    print(h.labels);
    print(h.stable);
    for (int i = 0; i <= 5; i++)
      cout << ' ' << h.counts[i];
    for (int i = 6; i <= 108; i++)
      assert(h.counts[i] == 0);
    cout << '\n';
  }
}
int main(int argc, char **argv) {
  for (int i = 0; i < H; i++)
    bits[i] = Row(1) << i;
  for (int i = 0; i < W; i++) {
    cin >> n[i];
    assert(n[i] > 0 && n[i] <= H);
    full[i] = (Row(1) << n[i]) - 1;
  }
  cin >> mark >> rank9;
  assert(mark == 12 && 0 < rank9 && rank9 < n[mark]);
  for (int i = 0; i < W; i++)
    for (int j = 0; j < W; j++) {
      int t = n[i] * n[j];
      for (int a = 0; a < n[i]; a++) {
        cin >> initial.r[i][j][a];
        assert(initial.r[i][j][a] <= full[j]);
        t -= popcount(initial.r[i][j][a]);
      }
      assert(i != j || !t);
      initial.missing[i][j] = t;
      if (i < j)
        initial.holes += t;
    }
  for (int i = 0; i < W; i++)
    for (int j = 0; j < W; j++)
      for (int a = 0; a < n[i]; a++)
        for (int b = 0; b < n[j]; b++)
          assert(bool(initial.r[i][j][a] & bits[b]) ==
                 bool(initial.r[j][i][b] & bits[a]));
  for (int z = 0; z < M; z++) {
    int u[W];
    for (int i = 0; i < W; i++)
      cin >> u[i];
    for (int i = 0; i < W; i++)
      for (int j = 0; j < W; j++)
        if (u[i] < u[j]) {
          lessThan[i][j] |= ((Mask(1) << z) | (Mask(1) << (z + M)));
          for (int k = 0; k < W; k++)
            if (u[k] < u[j])
              diff[i][j][k] |= ((Mask(1) << z) | (Mask(1) << (z + M)));
        }
  }
  assert(!cin.fail());
  if (argc > 1 && atoi(argv[1]) == 2)
    ALL |= RIGHT;
  solve();
}
