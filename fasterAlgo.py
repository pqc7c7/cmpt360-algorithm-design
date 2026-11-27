from collections import Counter


def lcs_three(a, b, c):
    m, n, p = len(a), len(b), len(c)
    dp = [
        [[0] * (p + 1) for _ in range(n + 1)]
        for _ in range(m + 1)
    ]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            for k in range(1, p + 1):
                if a[i-1] == b[j-1] == c[k-1]:
                    dp[i][j][k] = dp[i-1][j-1][k-1] + 1
                else:
                    dp[i][j][k] = max(
                        dp[i-1][j][k],
                        dp[i][j-1][k],
                        dp[i][j][k-1]
                    )

    result = []
    i, j, k = m, n, p
    while i > 0 and j > 0 and k > 0:
        if a[i-1] == b[j-1] == c[k-1]:
            result.append(a[i-1])
            i -= 1
            j -= 1
            k -= 1
        elif dp[i][j][k] == dp[i-1][j][k]:
            i -= 1
        elif dp[i][j][k] == dp[i][j-1][k]:
            j -= 1
        else:
            k -= 1

    return "".join(reversed(result))


def longest_cubic_subsequence(s):
    n = len(s)
    best = ""
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            x = lcs_three(s[:i], s[i:j], s[j:])
            if len(x) > len(best):
                best = x
    return best * 3


def frequency_upper_bound(a, b, c):
    fa, fb, fc = Counter(a), Counter(b), Counter(c)
    return sum(min(fa[ch], fb[ch], fc[ch]) for ch in fa)


def longest_cubic_subsequence_pruned(s):
    n = len(s)
    best = ""
    stats = {"total_splits": 0, "pruned_splits": 0, "dp_calls": 0}
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            stats["total_splits"] += 1
            a, b, c = s[:i], s[i:j], s[j:]
            if frequency_upper_bound(a, b, c) <= len(best):
                stats["pruned_splits"] += 1
                continue
            stats["dp_calls"] += 1
            x = lcs_three(a, b, c)
            if len(x) > len(best):
                best = x
    return best * 3, stats


def build_prefix_counts(s):
    prefix = {}
    for ch in sorted(set(s)):
        counts = [0]
        for current in s:
            counts.append(counts[-1] + int(current == ch))
        prefix[ch] = counts
    return prefix


def prefix_upper_bound(prefix, i, j, n):
    upper_bound = 0
    for counts in prefix.values():
        fa = counts[i]
        fb = counts[j] - counts[i]
        fc = counts[n] - counts[j]
        upper_bound += min(fa, fb, fc)
    return upper_bound


def longest_cubic_subsequence_prefix(s):
    n = len(s)
    best = ""
    prefix = build_prefix_counts(s)
    stats = {"total_splits": 0, "pruned_splits": 0, "dp_calls": 0}
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            stats["total_splits"] += 1
            ub = prefix_upper_bound(prefix, i, j, n)
            if ub <= len(best):
                stats["pruned_splits"] += 1
                continue
            stats["dp_calls"] += 1
            x = lcs_three(s[:i], s[i:j], s[j:])
            if len(x) > len(best):
                best = x
    return best * 3, stats


def longest_cubic_subsequence_sorted(s):
    n = len(s)
    best = ""
    prefix = build_prefix_counts(s)
    splits = []

    for i in range(1, n - 1):
        for j in range(i + 1, n):
            ub = prefix_upper_bound(prefix, i, j, n)
            splits.append((ub, i, j))

    splits.sort(key=lambda item: item[0], reverse=True)
    stats = {"total_splits": len(splits), "pruned_splits": 0, "dp_calls": 0}

    for index, (ub, i, j) in enumerate(splits):
        if ub <= len(best):
            stats["pruned_splits"] = len(splits) - index
            break
        stats["dp_calls"] += 1
        x = lcs_three(s[:i], s[i:j], s[j:])
        if len(x) > len(best):
            best = x

    return best * 3, stats


def run_tests():
    cases = [
        ("abc", "ac", "adc", 2),
        ("atcgt", "atgc", "atgca", 3),
        ("abc", "abc", "abc", 3),
        ("abc", "def", "ghi", 0),
        ("", "abc", "abc", 0),
    ]
    for a, b, c, expected in cases:
        result = lcs_three(a, b, c)
        assert len(result) == expected, (a, b, c, result, expected)
        for source in (a, b, c):
            it = iter(source)
            assert all(ch in it for ch in result)
        print(f"{a!r}, {b!r}, {c!r} -> {result!r}")
    print("All 5 tests passed.")


def run_comparison_tests():
    from baseline import longest_cubic_subsequence as baseline
    from baseline import is_subsequence
    from itertools import product

    cases = ["", "abc", "aa", "aaa", "ababab", "aaaaaaa", "atcgtatgcatgca"]
    def check(s):
        expected = baseline(s)
        result = longest_cubic_subsequence(s)
        assert len(result) == len(expected), (s, expected, result)
        assert len(result) % 3 == 0
        assert result == result[:len(result)//3] * 3
        assert is_subsequence(result, s)
        pruned, stats = longest_cubic_subsequence_pruned(s)
        assert len(pruned) == len(expected)
        assert len(pruned) % 3 == 0
        assert pruned == pruned[:len(pruned)//3] * 3
        assert is_subsequence(pruned, s)
        assert stats["total_splits"] == stats["pruned_splits"] + stats["dp_calls"]
        expected_splits = (len(s)-1)*(len(s)-2)//2 if len(s) >= 3 else 0
        assert stats["total_splits"] == expected_splits
        prefix_result, prefix_stats = longest_cubic_subsequence_prefix(s)
        assert len(prefix_result) == len(expected)
        assert len(prefix_result) % 3 == 0
        assert prefix_result == prefix_result[:len(prefix_result)//3] * 3
        assert is_subsequence(prefix_result, s)
        assert prefix_stats == stats
        assert prefix_result == pruned
        sorted_result, sorted_stats = longest_cubic_subsequence_sorted(s)
        assert len(sorted_result) == len(expected)
        assert len(sorted_result) % 3 == 0
        assert sorted_result == sorted_result[:len(sorted_result)//3] * 3
        assert is_subsequence(sorted_result, s)
        assert sorted_stats["total_splits"] == expected_splits
        assert sorted_stats["total_splits"] == sorted_stats["pruned_splits"] + sorted_stats["dp_calls"]
        assert sorted_stats["dp_calls"] <= prefix_stats["dp_calls"]
        prefix = build_prefix_counts(s)
        for i in range(1, len(s)-1):
            for j in range(i+1, len(s)):
                assert prefix_upper_bound(prefix, i, j, len(s)) == frequency_upper_bound(s[:i], s[i:j], s[j:])
        return expected, result, pruned, stats

    for s in cases:
        expected, result, pruned, stats = check(s)
        sorted_result, sorted_stats = longest_cubic_subsequence_sorted(s)
        print(f"{s!r}: sorted={sorted_result!r}, sorted_stats={sorted_stats}")
        print(f"{s!r}: baseline={expected!r}, faster={result!r}, pruned={pruned!r}, prefix={pruned!r}, stats={stats}")

    count = 0
    for n in range(9):
        for chars in product("ab", repeat=n):
            check("".join(chars))
            count += 1
    print(f"All {len(cases)} example tests and {count} exhaustive comparison tests passed (all five algorithms and upper bounds).")


if __name__ == "__main__":
    run_tests()
    run_comparison_tests()
