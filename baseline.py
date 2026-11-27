from itertools import combinations


def is_subsequence(target, s):
    j = 0

    for ch in s:
        if j < len(target) and ch == target[j]:
            j += 1

    return j == len(target)

def longest_cubic_subsequence(s):
    n = len(s)
    for k in range(n // 3, 0, -1):
        for chars in combinations(s, k):
            x = "".join(chars)
            candidate = x * 3
            if is_subsequence(candidate, s):
                return candidate
    return ""

def run_tests():
    cases = [
        ("", 0),
        ("abc", 0),
        ("aa", 0),
        ("aaa", 3),
        ("ababab", 6),
        ("aaaaaaa", 6),
        ("atcgtatgcatgca", 9),
    ]
    for s, expected_length in cases:
        result = longest_cubic_subsequence(s)
        k = len(result) // 3
        assert len(result) == expected_length
        assert len(result) % 3 == 0 and result == result[:k] * 3
        assert is_subsequence(result, s)
        print(f"PASS: {s!r} -> {result!r}, length = {len(result)}")


if __name__ == "__main__":
    run_tests()
