#define XXIII_CHECK_SPAN
#include "../twentythree/replay.cpp"
// Eliminate all three supplier columns before inspecting any opposite factor.
int main() {
  Term base[23];
  for (auto &t : base)
    for (auto &u : t)
      std::cin >> u;
  U mask, x, b[7];
  int s;
  std::cin >> mask >> s >> x;
  for (auto &y : b)
    std::cin >> y;
  Tensor T;
  for (int i = 0; i < 23; i++)
    if (mask >> i & 1)
      T.push_back(base[i]);
  T = project(T, s, x);
  U raw[4];
  while (std::cin >> raw[0] >> raw[1] >> raw[2] >> raw[3]) {
    U col[4] = {};
    for (int j = 0; j < 4; j++)
      for (int k = 0; k < 7; k++)
        if (raw[j] >> k & 1)
          col[j] ^= b[k];
    Tensor w = T;
    for (int j = 0; j < 4; j++) {
      assert(col[j]);
      w = project(w, s, col[j]);
      for (int l = j + 1; l < 4; l++)
        if (col[l] & (col[j] & -col[j]))
          col[l] ^= col[j];
    }
    std::cout << raw[0] << " " << raw[1] << " " << raw[2];
    for (int i = 0; i < 3; i++) {
      Space q(w, i);
      std::cout << " " << q.rank() << " " << (q.rank() >= 7 && rejects(q, 10));
    }
    std::cout << "\n";
  }
}
