// Run the two-dimensional quotient test on a maximal nine-dimensional cut.
#define NINE_LIBRARY
#include "../nine/windows.cpp"

int main() {
  U a[23][3];
  for (auto &row : a)
    for (auto &x : row)
      if (!(std::cin >> x))
        return 1;
  Cut cuts[3];
  for (int i = 0; i < 3; i++)
    cuts[i].init(a, i);
  Work work;
  long long count[7] = {};
  for (U mask = (1u << 12) - 1; mask < (1u << 23);) {
    for (auto &c : cuts) {
      Basis b = c.basis(mask);
      if (b.rank == 9) {
        int reason = test(c, b, work, 11);
        ++count[reason];
        if (!reason)
          std::cout << mask << " ";
        break;
      }
    }
    U s = mask & -mask, t = mask + s;
    mask = t | (((mask ^ t) >> 2) / s);
  }
  std::cout << "\n"
            << count[0] << " " << count[3] << " " << count[6] << " "
            << work.classes << " " << work.pairs << " " << work.joins << " "
            << work.checks << "\n";
}
