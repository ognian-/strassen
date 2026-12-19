// Index ten-dimensional extensions by their reduced binary matrix rows.
#define XVI_MATRIX_LIBRARY
#include "../sixteen/matrix.cpp"
#include <unordered_map>
using Space = std::array<Matrix, 10>;
struct Hash {
  size_t operator()(const Space &a) const {
    size_t z = 0;
    for (auto m : a)
      z = (z ^ uint64_t(m) ^ uint64_t(m >> 61)) * 0x9e3779b97f4a7c15ULL;
    return z;
  }
};
std::unordered_map<Space, bool, Hash> memo;
long long projections, wide, internal, queries, lowfailed, hits, closed,
    closedWide, closedInside;
Space canonical(std::vector<Matrix> piv, Matrix point) {
  Matrix added = reduce(point, piv);
  assert(added && piv.size() == 9);
  piv.push_back(added);
  std::sort(piv.rbegin(), piv.rend());
  Space key;
  for (int i = 9; i >= 0; i--) {
    Matrix x = piv[i];
    for (int j = i + 1; j < 10; j++)
      x = std::min(x, x ^ key[j]);
    key[i] = x;
  }
  return key;
}

using Row17 = std::pair<U, Matrix>;
using Rows = std::vector<Row17>;
long long deficit = 0, fallback = 0;

bool decide(const std::vector<Matrix> &piv, Basis inside,
            std::map<Matrix, Family> &f, const Rows &twos, const Rows &threes,
            Basis low) {
  projections++;
  wide += f.size() > 21;
  internal += inside.rank >= 3;
  // Keep the strongest labels first. No completion remains once the
  // suffix of labels can no longer reach five internal coordinates.
  std::vector<decltype(f.begin())> keys;
  for (auto i = f.begin(); i != f.end(); ++i)
    keys.push_back(i);
  std::stable_sort(keys.begin(), keys.end(), [](auto x, auto y) {
    return x->second.differences.rank > y->second.differences.rank;
  });
  std::vector<int> bound(keys.size());
  Basis pool = inside;
  for (int i = int(keys.size()) - 1; i >= 0; i--) {
    join(pool, keys[i]->second.differences);
    bound[i] = pool.rank;
  }
  Cut cut;
  Basis units;
  for (int j = 0; j < 10; j++) {
    units.add(1u << j);
    if (j < 9)
      cut.companion[j] = piv[j];
  }
  Rows shifted;
  for (int h = 0; h < (int)keys.size() && bound[h] >= 5; h++) {
    auto pt = keys[h]->second.point;
    queries++;
    Basis lo = low;
    shifted.clear();
    for (auto [i, w] : threes)
      if (mrank(pt ^ w) == 2) {
        lo.add(i);
        shifted.push_back({i, pt ^ w});
      }
    if (lo.rank < 8) {
      lowfailed++;
      continue;
    }
    // Quotient by the new product. With cost twelve a ten-space
    // needs nine dimensions from its internal points and differences
    // in at most three productive classes.
    Basis in = keys[h]->second.differences;
    in.add(1u << 23);
    if (in.rank < 6) {
      auto ext = piv;
      ext.push_back(keys[h]->first);
      std::sort(ext.rbegin(), ext.rend());
      std::map<Matrix, Family> groups;
      for (auto [i, w] : twos)
        if (outside(in, i)) {
          catalogue(w, i, ext, groups, in);
          if (mrank(pt ^ w) == 2)
            shifted.push_back({i, pt ^ w});
        }
      for (auto [i, w] : shifted)
        if (outside(in, i))
          catalogue(w, i | (1u << 23), ext, groups, in);
      int top[4] = {};
      for (auto &[y, r] : groups) {
        int g = r.differences.rank - in.rank;
        for (int i = 0; i < 3; i++)
          if (top[i] < g)
            std::swap(g, top[i]);
      }
      if (in.rank + top[0] + top[1] + top[2] < 9) {
        deficit++;
        continue;
      }
    }
    auto key = canonical(piv, pt);
    auto it = memo.find(key);
    if (it != memo.end()) {
      hits++;
      if (it->second)
        return true;
      continue;
    }
    if (memo.size() >= 200000)
      memo.clear();
    fallback++;
    if (!cut.cache.size())
      cut.cache.resize(1024);
    cut.companion[9] = pt;
    std::fill(cut.cache.begin() + 512, cut.cache.end(), 0);
    Work work;
    bool ok = !test(cut, units, work, 12);
    memo.emplace(key, ok);
    if (ok)
      return true;
  }
  closed++;
  closedWide += f.size() > 21;
  closedInside += inside.rank >= 3;
  return false;
}
bool scan17(Probe &q, bool flip, int rank) {
  auto point = [&](U x) {
    Matrix y = q.c.matrix(x);
    return flip ? transpose9(y) : y;
  };
  std::vector<std::pair<U, Matrix>> pairs;
  std::vector<std::pair<U, Matrix>> entering[512];
  for (U x : q.pairs)
    pairs.push_back({x, point(x)});
  Rows four[512], triples;
  U all[512] = {};
  int len = 1;
  for (U t : q.b.pivot)
    if (t) {
      for (int i = 0; i < len; i++)
        all[i + len] = all[i] ^ t;
      len *= 2;
    }
  for (int j = 1; j < len; j++) {
    U x = all[j];
    int r = q.c.rank(x);
    if (r != 3 && r != 4)
      continue;
    Matrix z = point(x);
    if (r == 3)
      triples.push_back({x, z});
    Basis b;
    for (Matrix m = transpose9(z); m; m >>= 9)
      b.add(m & 511);
    U span[16] = {};
    int n = 1;
    for (U v : b.pivot)
      if (v) {
        for (int j = 0; j < n; j++) {
          span[j + n] = v ^ span[j];
          (r == 3 ? entering : four)[span[j + n]].push_back({x, z});
        }
        n *= 2;
      }
  }
  std::vector<Matrix> rows;
  Basis active;
  for (U x : q.b.pivot)
    if (x) {
      Matrix y = point(x);
      rows.push_back(y);
      for (Matrix w = transpose9(y); w; w >>= 9)
        active.add(w & 511);
    }
  assert(active.rank == rank);
  bool drops[512] = {};
  U sub[512] = {};
  int dim = 1;
  for (U x : q.one_space.pivot)
    if (x) {
      for (int l = 0; l < dim; l++) {
        U a = sub[l + dim] = x ^ sub[l];
        if (q.c.rank(a) == 1) {
          Matrix y = transpose9(point(a));
          while (!(y & 511))
            y >>= 9;
          drops[y & 511] = true;
        }
      }
      dim *= 2;
    }
  auto possible = [&](U v) {
    tested++;
    if (drops[v])
      return true;
    Basis low = q.two_space;
    for (auto [x, z] : entering[v])
      low.add(x);
    if (low.rank < 5)
      return false;
    if (q.one_space.rank >= 5)
      return true;
    auto project = [&](Matrix y) {
      return y ^ outer(v, (y >> (9 * __builtin_ctz(v))) & 511);
    };
    std::vector<Matrix> piv;
    for (Matrix y : rows) {
      Matrix w = reduce(project(y), piv);
      if (!w)
        return true; // projected rank may fall
      piv.push_back(w);
      std::sort(piv.rbegin(), piv.rend());
    }
    Basis inside = q.one_space;
    for (auto [x, z] : pairs)
      if (one(project(z)))
        inside.add(x);
    if (inside.rank >= 5)
      return true;
    catalogues++;
    std::map<Matrix, Family> f;
    Rows twos, threes;
    for (auto list : {&pairs, &entering[v]})
      for (auto [x, z] : *list)
        if (outside(inside, x)) {
          Matrix w = project(z);
          catalogue(w, x, piv, f, inside);
          twos.push_back({x, w});
        }
    for (auto list : {&triples, &four[v]})
      for (auto [x, z] : *list)
        if (outside(inside, x))
          threes.push_back({x, project(z)});
    return decide(piv, inside, f, twos, threes, low);
  };
  Basis accepted;
  U span[512] = {};
  int n = 1;
  for (U v : active.pivot)
    if (v) {
      for (int j = 0; j < n; j++) {
        U w = span[j + n] = v ^ span[j];
        if (outside(accepted, w) && possible(w))
          accepted.add(w);
        if (accepted.rank == rank)
          return true;
      }
      n *= 2;
    }
  return false;
}

#ifndef XVII_LIBRARY

int main() {
  Survey s;
  for (auto &row : s.a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  for (int k = 0; k < 3; k++)
    s.c[k].init(s.a, k);
  U mask;
  int total = 0;
  while (std::cin >> mask) {
    total++;
    for (int k = 0; k < 3; k++) {
      s.b[k] = s.c[k].basis(mask);
      s.ranks[k] = s.b[k].rank;
    }
    for (int k = 0; k < 3; k++)
      if (s.ranks[k] == 9) {
        Probe q(s.c[k], s.b[k]);
        if (!scan17(q, false, s.ranks[(k + 1) % 3]) ||
            !scan17(q, true, s.ranks[(k + 2) % 3])) {
          std::cout << mask << "\n";
          break;
        }
      }
  }
  std::cout << "stats " << total;
  for (long long v :
       {tested, projections, wide, internal, queries, lowfailed, hits, closed,
        closedWide, closedInside, deficit, fallback})
    std::cout << " " << v;
  std::cout << std::endl;
}
#endif
