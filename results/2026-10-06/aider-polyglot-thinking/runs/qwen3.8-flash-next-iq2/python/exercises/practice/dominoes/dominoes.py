def can_chain(dominoes):
    if not dominoes:
        return []

    if len(dominoes) == 1:
        if dominoes[0][0] == dominoes[0][1]:
            return [dominoes[0]]
        return None

    def backtrack(remaining, chain):
        if not remaining:
            if chain[0][0] == chain[-1][1]:
                return list(chain)
            return None

        for i in range(len(remaining)):
            stone = remaining[i]
            new_remaining = remaining[:i] + remaining[i+1:]

            if not chain or chain[-1][1] == stone[0]:
                chain.append(stone)
                result = backtrack(new_remaining, chain)
                if result is not None:
                    return result
                chain.pop()

            if stone[0] != stone[1]:
                flipped = (stone[1], stone[0])
                if not chain or chain[-1][1] == flipped[0]:
                    chain.append(flipped)
                    result = backtrack(new_remaining, chain)
                    if result is not None:
                        return result
                    chain.pop()

        return None

    return backtrack(list(dominoes), [])
