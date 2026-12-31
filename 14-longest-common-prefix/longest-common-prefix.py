class Solution:
    def longestCommonPrefix(self, strs: list[str]) -> str:

        if len(strs) == 1 :
            res = strs[0]
            return res
        result = str()
        temp = strs[0]
        for word in strs[1::1] :
            result=""
            for i,j in zip(word,temp) :
                if  i == j :
                    result+=i
                else :
                    break
            temp = result

        return result   