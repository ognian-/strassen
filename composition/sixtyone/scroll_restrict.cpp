// Restriction evaluation and one-sided rank certificates on a triangular grid.
#include <iostream>
#include <vector>

int main() {
    int p, n, rows;
    if (!(std::cin >> p >> n >> rows) || p != 331 || n != 1365 || rows != 1717)
        return 2;
    std::vector<std::vector<int>> piv(n);
    std::vector<int> v(n), inv(p), used;
    for (int i=1; i<p; ++i)
        for (int k=1; k<p; ++k)
            if (i*k%p==1) inv[i]=k;
    for (int i=0; i<rows; ++i) {
        int w[5][12];
        for (auto &row: w) {
            row[0]=1;
            if (!(std::cin >> row[1]) || row[1] < 0 || row[1] >= p) return 2;
            for (int k=2; k<=11; ++k) row[k]=row[k-1]*row[1]%p;
        }
        int r=0;
        for (int a=0; a<=11; ++a)
            for (int b=0; b<=11-a; ++b)
                for (int c=0; c<=11-a-b; ++c)
                    for (int d=0; d<=11-a-b-c; ++d)
                        v[r++]=w[0][a]*w[1][b]%p*w[2][c]%p*w[3][d]%p*w[4][11-a-b-c-d]%p;
        if (r != n) return 3;
        // Congruent nonnegative representatives. Any unnormalized entry
        // is at most 330 + 1365 * 330^2, fitting in a 32-bit signed integer.
        for (int j=0; j<n; ++j) {
            int coeff=v[j]%p;
            if (!coeff) continue;
            if (piv[j].empty()) {
                auto &b=piv[j];
                b.resize(n);
                for (int k=j; k<n; ++k) b[k]=v[k]%p*inv[coeff]%p;
                used.push_back(i);
                break;
            }
            int factor=p-coeff;
            const auto &b=piv[j];
            for (int k=j+1; k<n; ++k) v[k]+=factor*b[k];
        }
    }
    std::cout << used.size() << "\n";
    for (int i: used) std::cout << i << " ";
    std::cout << "\n";
    for (int j=0; j<n; ++j) if (piv[j].empty()) std::cout << j << " ";
    std::cout << "\n";
}
