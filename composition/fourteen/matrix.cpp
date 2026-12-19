// Joint productive classes in the projected binary quotient of dimension three.
#define XIII_MATRIX_LIBRARY
#include "../thirteen/matrix.cpp"

long long quads = 0, lines = 0, rejected = 0, joined = 0;

void join(Basis &b, const Basis &a) {
  for (auto v : a.pivot)
    if (v)
      b.add(v);
}
struct PairSum {
  Matrix sum;
  int i, j, next;
};
bool joint(std::map<Matrix, Family> &f, const Basis &inside) {
  // The union of the differences and inside spans at least five.
  // A single class reaching three can be extended by at most two
  // further classes. A pair reaching four needs at most one more.
  std::vector<Matrix> key;
  std::vector<const Basis *> a;
  std::vector<int> rich;
  for (auto &[m, v] : f) {
    if (v.differences.rank >= 3)
      return true;
    if (v.differences.rank == 2) {
      for (int i : rich) {
        Basis b = *a[i];
        join(b, v.differences);
        if (b.rank >= 4)
          return true;
      }
      rich.push_back(key.size());
    }
    a.push_back(&v.differences);
    key.push_back(m);
  }
  // Any three remaining classes span at most four, since each
  // pair of two-dimensional spaces intersects.
  const int n = a.size();
  std::vector<std::array<int, 3>> triangles;
  std::vector<PairSum> pairs;
  pairs.reserve(n * (n - 1) / 2);
  int len = 32;
  while (len < n * n)
    len *= 2;
  std::vector<int> bucket(len, -1);
  auto hash = [&](Matrix x) {
    uint64_t z = (uint64_t)x ^ (uint64_t)(x >> 64);
    return int(((z ^ (z >> 27)) * 0x9e3779b97f4a7c15ULL) >>
               __builtin_clzll(len - 1));
  };
  for (int i = 0; i < n; i++)
    for (int j = 0; j < i; j++) {
      Matrix m = key[i] ^ key[j];
      if (m > key[i]) {
        auto it = std::lower_bound(key.begin() + i + 1, key.end(), m);
        if (it != key.end() && *it == m) {
          int k = it - key.begin();
          lines++;
          Basis b = *a[i];
          join(b, *a[j]);
          join(b, *a[k]);
          if (b.rank >= 4)
            return true;
          // A line of three one-dimensional gains can miss a whole two-space.
          if (b.rank == 3)
            for (int r : rich) {
              Basis u = b;
              join(u, *a[r]);
              if (u.rank >= 5)
                return true;
            }
          triangles.push_back({i, j, k});
        }
      }
      // A four-set without a triangle must have xor zero. If all
      // gains are one it cannot alone span five.
      if (!rich.empty()) {
        int h = hash(m);
        for (int l = bucket[h]; l != -1; l = pairs[l].next) {
          auto p = pairs[l];
          if (p.sum != m || p.i >= j)
            continue;
          quads++;
          Basis b = *a[i];
          join(b, *a[j]);
          join(b, *a[p.i]);
          join(b, *a[p.j]);
          if (b.rank >= 5)
            return true;
        }
        pairs.push_back({m, i, j, bucket[h]});
        bucket[h] = pairs.size() - 1;
      }
    }
  // Any five points in a Fano plane contain two intersecting
  // lines. Test all productive labels in the plane they generate.
  for (auto it = triangles.begin(); it != triangles.end(); it++)
    for (auto jt = triangles.begin(); jt != it; jt++) {
      for (int k : *it)
        if (std::find(jt->begin(), jt->end(), k) != jt->end()) {
          joined++;
          Basis b = inside;
          int x = -1, y = -1;
          for (int i : *it) {
            join(b, *a[i]);
            if (i != k)
              x = i;
          }
          for (int i : *jt) {
            join(b, *a[i]);
            if (i != k)
              y = i;
          }
          Matrix z = key[x] ^ key[y];
          for (Matrix m : {z, z ^ key[k]}) {
            auto pos = f.find(m);
            if (pos != f.end())
              join(b, pos->second.differences);
          }
          if (b.rank >= 5)
            return true;
        }
    }
  rejected++;
  return false;
}

#ifndef XIV_MATRIX_LIBRARY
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
        if (!spans(q, false, s.ranks[(k + 1) % 3], joint) ||
            !spans(q, true, s.ranks[(k + 2) % 3], joint)) {
          std::cout << mask << "\n";
          break;
        }
      }
  }
  std::cout << "stats " << total << " " << tested << " " << catalogues << " "
            << rejected << " " << lines << " " << quads << " " << joined
            << std::endl;
}
#endif
