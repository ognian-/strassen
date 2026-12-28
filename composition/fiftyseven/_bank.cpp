#include "_bank.hpp"
using namespace ledger;
int main(int argc, char **argv) {
  int j, scale;
  cin >> j >> scale;
  assert(j >= 1 && j <= 100);
  if (scale > 0)
    tariff(scale);
  int prices[2 * N + 1];
  copy(z, z + 2 * N + 1, prices);
  for (int i = 2; i < argc; ++i) {
    Tape g;
    g.load(argv[i]);
    g.build();
    cout << "test " << g.id << "\n";
    unit = 1;
    fill(z, z + 2 * N + 1, 0);
    if (!g.cut(2 * j, 2 * j, false))
      continue;
    if (scale <= 0)
      continue;
    copy(prices, prices + 2 * N + 1, z);
    unit = scale;
    if (string(argv[1]) == "trial")
      g.cut(2 * j * unit, 2 * j, false);
    else
      g.cut(2 * j * unit, 2 * j + 10);
    cout << flush;
  }
}
