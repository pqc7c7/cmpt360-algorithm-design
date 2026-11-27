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
        return expected, result

    for s in cases:
        expected, result = check(s)
        print(f"{s!r}: baseline={expected!r}, faster={result!r}")

    count = 0
    for n in range(9):
        for chars in product("ab", repeat=n):
            check("".join(chars))
            count += 1
    print(f"All {len(cases)} example tests and {count} exhaustive comparison tests passed.")


if __name__ == "__main__":
    run_tests()
    run_comparison_tests()
