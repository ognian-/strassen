// Extend a productive point first, leaving a binary quotient of dimension two.
#define XV_MATRIX_LIBRARY
#include "../fifteen/matrix.cpp"
long long singles = 0, pairs16 = 0, accepted16 = 0, closed16 = 0;

// In a plane supported by a point or a line the differences must
// already span five. Select a point on any such support.
Matrix choose(const std::map<Matrix, Family> &f) {
  for (auto &[key, cl] : f)
    if (cl.differences.rank >= 5) {
      singles++;
      return key;
    }
  for (auto i = f.begin(); i != f.end(); ++i)
    for (auto j = f.begin(); j != i; ++j) {
      auto k = f.find(i->first ^ j->first);
      if (k != f.end() && k->first < i->first)
        continue;
      auto best = i;
      Basis b = i->second.differences;
      for (auto u : {j, k})
        if (u != f.end()) {
          join(b, u->second.differences);
          if (best->second.differences.rank < u->second.differences.rank)
            best = u;
        }
      if (b.rank >= 5) {
        pairs16++;
        return best->first;
      }
    }
  return 0;
}

bool extend16(const std::map<Matrix, Family> &catalog, const Basis &inside,
              const std::vector<Matrix> &rows, const Basis &coords) {
  auto before = short_span;
  bool answer = complete(catalog, inside, rows, coords);
  if (before == short_span)
    return answer;
  auto f = catalog;
  Cut cut;
  Basis units;
  for (int j = 0; j < 10; j++) {
    units.add(1u << j);
    if (j < 9)
      cut.companion[j] = rows[j];
  }
  cut.cache.resize(1024);
  while (Matrix k = choose(f)) {
    cut.companion[9] = f.at(k).point;
    std::fill(cut.cache.begin() + 512, cut.cache.end(), 0);
    Work work;
    if (!test(cut, units, work, 12)) {
      accepted16++;
      return true;
    }
    // No successful plane can contain this label, even as a singleton.
    f.erase(k);
  }
  // Successful planes can use only surviving productive labels.
  // Any deleted label encountered as a fourth point is harmless since
  // a plane containing it cannot give a cover even with all differences.
  bool pass = complete(f, inside, rows, coords);
  assert(short_span == before + 1);
  closed16 += !pass;
  return pass;
}
#ifndef XVI_MATRIX_LIBRARY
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
        if (!spans(q, false, s.ranks[(k + 1) % 3], joint, extend16) ||
            !spans(q, true, s.ranks[(k + 2) % 3], joint, extend16)) {
          std::cout << mask << "\n";
          break;
        }
      }
  }
  std::cout << "stats " << total << " " << tested << " " << catalogues << " "
            << capped << " " << short_span << " " << planes_seen << " "
            << shift_checks << " " << found << " " << eliminated << " "
            << singles << " " << pairs16 << " " << accepted16 << " " << closed16
            << std::endl;
}
#endif
