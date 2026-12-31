class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:
        prefix = strs[0]
        for word in strs[1:]:
            k = 0
            for i, j in zip(word, prefix):
                if i != j:
                    break
                k += 1
            prefix = prefix[:k]
            if not prefix:
                return ""
        return prefix