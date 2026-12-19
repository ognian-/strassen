// Count actual independent products in three-dimensional extensions.
// Retain XIV's test as a precondition for the low internal ranks.
#define XIV_MATRIX_LIBRARY
#include "../fourteen/matrix.cpp"
long long capped = 0, short_span = 0, planes_seen = 0, shift_checks = 0,
          found = 0, eliminated = 0;

bool complete(const std::map<Matrix, Family> &f, const Basis &inside,
              const std::vector<Matrix> &rows, const Basis &coords) {
  if (f.size() > 21) {
    capped++;
    return true;
  }
  std::vector<Matrix> keys;
  std::vector<Family> data;
  // If the productive support could have dimension one or two,
  // its possible singleton extensions are left open.
  for (auto &[key, cl] : f) {
    if (cl.differences.rank >= 5) {
      short_span++;
      return true;
    }
    for (int i = 0; i < (int)keys.size(); i++) {
      Basis b = cl.differences;
      join(b, data[i].differences);
      auto it = f.find(key ^ keys[i]);
      if (it != f.end())
        join(b, it->second.differences);
      if (b.rank >= 5) {
        short_span++;
        return true;
      }
    }
    keys.push_back(key);
    data.push_back(cl);
  }
  Matrix w[512];
  U ix[512];
  int size = 0;
  auto fill = [&]() {
    size = 1;
    w[0] = 0;
    ix[0] = 0;
    int t = 0;
    for (U x : coords.pivot)
      if (x) {
        for (int i = 0; i < size; i++) {
          w[i + size] = w[i] ^ rows[t];
          ix[i + size] = ix[i] ^ x;
        }
        size *= 2;
        t++;
      }
    assert(size == 512);
  };
  // Only the lexicographically first independent triple of productive
  // keys is needed for each plane. A nonbasis key can replace any larger
  // basis member appearing in its expression.
  for (int i = 2; i < (int)keys.size(); i++)
    for (int j = 1; j < i; j++)
      for (int k = 0; k < j; k++) {
        Matrix a = keys[i], b = keys[j], c = keys[k];
        if ((a ^ b) == c)
          continue;
        Matrix other[] = {a ^ b, a ^ c, b ^ c, a ^ b ^ c};
        Basis d = data[i].differences;
        join(d, data[j].differences);
        join(d, data[k].differences);
        bool first = true;
        for (int h = 0; h < 4; h++) {
          auto it = f.find(other[h]);
          if (it != f.end()) {
            if (other[h] < (h == 2 ? b : a)) {
              first = false;
              break;
            }
            join(d, it->second.differences);
          }
        }
        if (!first || d.rank < 5)
          continue;
        planes_seen++;
        if (!size)
          fill();
        Matrix x = data[i].point, y = data[j].point, z = data[k].point;
        Matrix reps[] = {x ^ y, x ^ z, y ^ z, x ^ y ^ z};
        // Differences within each class are already in d. Thus at most
        // one actual product per remaining class can increase the rank.
        int remaining = 4;
        for (auto m : reps) {
          if (d.rank + remaining < 9 || d.rank == 9)
            break;
          remaining--;
          shift_checks++;
          for (int l = 0; l < size; l++)
            if (one(m ^ w[l])) {
              d.add(ix[l]);
              break;
            }
        }
        if (d.rank == 9) {
          found++;
          return true;
        }
      }
  eliminated++;
  return false;
}
#ifndef XV_MATRIX_LIBRARY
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
        if (!spans(q, false, s.ranks[(k + 1) % 3], joint, complete) ||
            !spans(q, true, s.ranks[(k + 2) % 3], joint, complete)) {
          std::cout << mask << "\n";
          break;
        }
      }
  }
  std::cout << "stats " << total << " " << tested << " " << catalogues << " "
            << capped << " " << short_span << " " << planes_seen << " "
            << shift_checks << " " << found << " " << eliminated << std::endl;
}
#endif
