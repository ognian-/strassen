// Zero-run reductions for an online parser with records of one or two
// bytes against the offline mixture. The last byte x is nonzero.
Mat identity() {
    Mat m = empty();
    for (int i = 0; i < n; i++)
        m[i][i] = 0;
    return m;
}
bool contains(const Bank &a, const Bank &b) {
    assert(a.size() == b.size());
    for (size_t j = 0; j < a.size(); j++)
        for (auto &v : b[j])
            if (!covered(a[j], v)) return false;
    return true;
}
Mat less(Mat a, int d) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (a[i][j] < INF) a[i][j] -= d;
    return a;
}
Mat singleton(int x) {
    Mat m = costs(x, 1);
    // Fictitious singletons at 17/2 with no change, or at 9
    // with an arbitrary change. All real width-one records remain.
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            m[i][j] = min(m[i][j], (i == j ? 17 : 18) * den / 2);
    return m;
}
int after_pair(int u) {
    int bits = std::bit_width(unsigned(256 * u - 23));
    return min(34, 5 + 2 * bits);
}
struct Run {
    std::vector<Mat> prefix;
    std::vector<End> E;
    std::vector<std::vector<Mat>> finish;
    int start, period, gain;
    Run() {
        assert(den % 2 == 0);
        Mat m1 = singleton(0), m2 = costs(0, 2), m4 = costs(0, 4);
        prefix.push_back(identity());
        start = -1;
        for (int t = 1; t <= 150 && start < 0; t++) {
            auto z = mul(prefix[t - 1], m1);
            if (t >= 2) merge(z, mul(prefix[t - 2], m2));
            if (t >= 4) merge(z, mul(prefix[t - 4], m4));
            prefix.push_back(z);
            for (int i = 4; i < t; i++) {
                int k = z[0][0] - prefix[i][0][0];
                bool ok = true;
                for (int l = 0; l < 4; l++)
                    if (less(prefix[t - l], k) != prefix[i - l]) {
                        ok = false;
                        break;
                    }
                if (ok) {
                    start = i;
                    period = t - i;
                    gain = k;
                    break;
                }
            }
        }
        assert(start > 0);
        // For x>=55 charge the online action at 255 and strengthen
        // the rival by using 55. Costs are nondecreasing there.
        for (int x = 1; x <= 55; x++)
            E.emplace_back(x == 55 ? 255 : x);
        for (int t = 0; t < start + period; t++) {
            std::vector<Mat> row;
            for (int i = 0; i < 55; i++) {
                int x = i + 1;
                auto m = mul(prefix[t], singleton(x));
                if (t >= 1) merge(m, mul(prefix[t - 1], costs(x, 2)));
                // Virtual 00x, unchanged state. The missing nine bits
                // pay for an arbitrary change on the following byte.
                if (t >= 2) merge(m, less(prefix[t - 2], -den * after_pair(x) + 9 * den));
                if (t >= 3) merge(m, mul(prefix[t - 3], costs(x, 4)));
                row.push_back(m);
            }
            finish.push_back(row);
        }
    }
    // More conservative alternative for long runs. One allowance
    // covers every rival start. The choice at the endpoint can still
    // depend on x, but no choice depends on the hidden rival state.
    Bank uniform(const Bank &U, int t) {
        V opt{};
        for (int a = 0; a < n; a++) {
            opt[a] = INF;
            for (auto &v : U[a]) {
                int b = *std::max_element(v.begin(), v.begin() + n);
                opt[a] = min(opt[a], b);
            }
        }
        V worst0 = constant(-INF), worst1 = worst0;
        for (int j = 0; j < 55; j++) {
            auto &end = E[j];
            int baseline = INF;
            for (int i = 0; i < n; i++)
                for (int k = 0; k < n; k++)
                    baseline = min(baseline, finish[t][j][i][k]);
            for (int a = 0; a < n; a++) {
                int x = INF, y = INF;
                for (int k = 0; k < n; k++) {
                    x = min(x, end.single[a][k] + opt[k]);
                    y = min(y, end.both[a][k] + opt[k]);
                }
                worst0[a] = max(worst0[a], x - baseline - (t + 1) * price);
                worst1[a] = max(worst1[a], y - baseline - (t + 1) * price);
            }
        }
        Bank out;
        for (int i = 0; i < n; i++)
            out.push_back(Rows{constant(worst0[i])});
        if (preview)
            for (int i = 0; i < n; i++)
                out.push_back(Rows{constant(worst1[i])});
        return out;
    }
    Bank next(const Bank &U, int limit, int &rounds) {
        std::vector<Bank> ends;
        for (int t = 0; t < start + period; t++) {
            if (t >= tail) {
                ends.push_back(uniform(U, t));
                continue;
            }
            Bank e;
            for (int j = 0; j < 55; j++) {
                require(e, close(U, E[j], finish[t][j], (t + 1) * price));
                if (size(e) > limit || trials > 4000000000LL) return {};
            }
            ends.push_back(e);
        }
        // One period of extra zeros discounts the entire bank by a
        // common amount. Require actual containment before accepting
        // a tail, even when some candidate strategies were pruned.
        Bank follow;
        for (rounds = 1; rounds <= 80; rounds++) {
            Bank f = follow;
            if (!f.empty()) shift(f, -gain - period * price);
            for (int k = start + period - 1; k >= start; k--) {
                if (f.empty())
                    f = ends[k];
                else {
                    f = before_zero(f);
                    require(f, ends[k]);
                }
                if (size(f) > limit) return {};
            }
            if (!follow.empty() && contains(f, follow)) break;
            follow = f;
        }
        if (rounds > 80) return {};
        for (int k = start - 1; k >= 0; k--) {
            follow = before_zero(follow);
            require(follow, ends[k]);
        }
        follow.resize(n);
        return follow;
    }
};
void verify(int limit) {
    assert(!crossing && !disclosed);
    int cap = read();
    keep = read();
    tail = read();
    assert(cap > 0 && keep >= 0 && tail > 0);
    Run r;
    std::printf("z %d %d %d\n", r.start, r.period, r.gain);
    std::fflush(stdout);
    Bank U(n, Rows{constant(0)});
    std::vector<Bank> past;
    std::vector<int> offsets;
    int off = 0;
    for (int k = 0; k <= limit; k++) {
        int hit = -1;
        // Include the offsets when testing containment. A repeat in
        // counts, extrema, or normalized costs alone cannot certify this.
        for (int j = 0; j < k; j++) {
            auto W = past[j];
            if (off > offsets[j]) continue;
            shift(W, offsets[j] - off);
            if (contains(U, W)) {
                hit = j;
                break;
            }
        }
        std::printf("u %d %d %d %d\n", k, off, size(U), hit);
        std::fflush(stdout);
        if (hit >= 0) return;
        if (k == limit) break;
        past.push_back(U);
        offsets.push_back(off);
        int rounds = 0;
        U = r.next(U, cap, rounds);
        if (U.empty()) break;
        int s = value(U);
        off += s;
        shift(U, -s);
        std::printf("t %d %lld\n", rounds, trials);
    }
    std::printf("limit\n");
}
