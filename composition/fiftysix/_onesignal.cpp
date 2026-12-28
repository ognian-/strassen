// Receiver costs on the earlier incidence masks, in child-first order.
#include "../fiftyfive/_mixpack.cpp"

extern "C" void price(int n, int setup, int a, int b, const int *offsets,
                      const int *pairs, const int *base, int *results) {
  // base triples are leaf fee with installation, installation, full inspection
  // fee. results have the two affine prices, installed bits, chosen split, or
  // -1 for leaf.
  for (int m = 0; m < n; m++) {
    const int *G = base + 3 * m;
    int *row = results + 4 * m;
    row[0] = 0;
    row[1] = G[0];
    row[2] = G[1];
    row[3] = -1;
    int64_t best = int64_t(b) * row[1];
    for (int k = offsets[m]; k < offsets[m + 1]; k++) {
      const int i = pairs[2 * k], j = pairs[2 * k + 1];
      assert(i < m && j < m);
      const int *x = results + 4 * i, *y = results + 4 * j;
      const int t = G[2] + x[0] + y[0];
      const int r = setup + x[1] + y[1];
      int64_t h = int64_t(a) * t + int64_t(b) * r;
      if (h < best ||
          (h == best && (t < row[0] || (t == row[0] && r < row[1])))) {
        best = h;
        row[0] = t;
        row[1] = r;
        row[2] = setup + x[2] + y[2];
        row[3] = k - offsets[m];
      }
    }
  }
}
