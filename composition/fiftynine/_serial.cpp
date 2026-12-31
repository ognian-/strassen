// Word 538. Rebuild the graph of serial aggregate use through cost 128.
#include "../fiftyseven/_bank.hpp"
#include "_signed538.hpp"

using namespace st;
using namespace std;

static void build(ledger::Tape &g) {
  g.start = 0;
  g.E = {{0, 1, codes.at(key(min(loan.a, loan.b), max(loan.a, loan.b)))}};
  deque<State> V{{}, first};
  vector<int> dist{0, 1};
  auto h = [&](int i) { return Hash()(V[i]); };
  auto q = [&](int i, int j) { return Same()(V[i], V[j]); };
  unordered_set<int, decltype(h), decltype(q)> ids(1600000, h, q);
  ids.insert(1);
  int date[17] = {}, price[130] = {}, single = 0;
  for (int j = OLD + 1; j <= N; j++)
    assert(types[j].u != recurring);
  for (int i = 1; i < int(V.size()); i++) {
    auto &s = V[i];
    int x = outstanding(s), l = dist[i];
    assert(x >= 0 && l <= 128 && loans_out(s) <= 1);
    single += loans_out(s);
    date[s.k]++;
    price[l]++;
    if (s.m > 128 - l || l >= 128)
      continue;
    branches(s, [&](int r) {
      if (x && abs(r) > OLD && newvalue[abs(r)] != x)
        return;
      State t = s;
      act(t, r);
      V.push_back(t);
      int k = V.size() - 1;
      auto [p, ok] = ids.insert(k);
      if (ok)
        dist.push_back(l + 1);
      else
        V.pop_back();
      g.E.push_back({i, *p, r});
    });
  }
  V.push_back(goal);
  g.finish = *ids.find(int(V.size()) - 1);
  V.pop_back();
  g.n = int(V.size());
  cout << "graph " << g.n << " " << g.E.size() << " " << g.finish << " "
       << dist[g.finish] << " " << single << "\n";
  cout << "dates";
  for (int k : date)
    cout << " " << k;
  cout << "\ndistances";
  for (int k : price)
    cout << " " << k;
  cout << "\n";
}

static void record(ledger::Tape &g, const string &path) {
  FILE *f = fopen(path.c_str(), "wb");
  int H[] = {0, g.n, int(g.E.size()), g.start, g.finish};
  assert(f && fwrite(H, sizeof(int), 5, f) == 5);
  assert(fwrite(g.E.data(), sizeof(ledger::Arc), g.E.size(), f) == g.E.size());
  assert(fclose(f) == 0);
}

int main(int argc, char **argv) {
  assert(argc == 2);
  st::init();
  ledger::Tape g;
  build(g);
  g.build();
  ledger::unit = 1;
  assert(g.cut(128, 128, false));
  record(g, argv[1]);
  // The prices for a single unsettled label are a negative control.
  for (int i = 1; i <= 630; i++) {
    int v = exterior::tariff[i];
    if (i == 142)
      v = -5;
    if (i == 259)
      v = -8;
    ledger::z[630 + i] = v;
    ledger::z[630 - i] = -v;
  }
  ledger::unit = 2;
  g.cut(256, 128, false);
}
