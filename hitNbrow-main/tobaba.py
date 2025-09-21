def initial_count():
    """
    最初の候補となる数字のリストを生成します。
    各数字は0000から9999の範囲で、重複する数字を含みません。
    """
    candidates = [[], []]
    for num in range(10000):
        s_num = str(num).zfill(4)  # 4桁のゼロ埋め文字列に変換
        if len(set(s_num)) == 4:  # 各桁の数字が重複していないか確認
            candidates[0].append(num)
            candidates[1].append(num)
    return candidates

def check(candidate, guess, hit_count, blow_count):
    """
    予想した数字と候補の数字のヒット数とブロー数が一致するか確認します。

    Args:
        candidate (int): 候補の数字
        guess (int): 予想した数字
        hit_count (int): 入力されたヒット数
        blow_count (int): 入力されたブロー数

    Returns:
        bool: ヒット数とブロー数が一致する場合はTrue、それ以外はFalse
    """
    s_candidate = str(candidate).zfill(4)
    s_guess = str(guess).zfill(4)
    hits = 0
    blows = 0

    # ヒット数を数える
    for i in range(4):
        if s_guess[i] == s_candidate[i]:
            hits += 1

    # ブロー数を数える
    for i in range(4):
        for j in range(4):
            if i == j:
                continue
            if s_guess[i] == s_candidate[j]:
                blows += 1

    return hits == hit_count and blows == blow_count

def check_shuffle(candidate, guess, hit_count, blow_count):
    """
    予想した数字と候補の数字のヒット数とブロー数が一致するか確認します。

    Args:
        candidate (int): 候補の数字
        guess (int): 予想した数字
        hit_count (int): 入力されたヒット数
        blow_count (int): 入力されたブロー数

    Returns:
        bool: ヒット数とブロー数が一致する場合はTrue、それ以外はFalse
    """
    s_candidate = str(candidate).zfill(4)
    s_guess = str(guess).zfill(4)
    blows = 0

    # ブロー数を数える
    for i in range(4):
        for j in range(4):
            if s_guess[i] == s_candidate[j]:
                blows += 1
    return blows == blow_count + hit_count

def narrowdown(candidates, guess, hit_count, blow_count):
    """
    ヒット数とブロー数に基づいて候補のリストを絞り込みます。

    Args:
        candidates (list): 現在の候補のリスト
        guess (int): 予想した数字
        hit_count (int): 入力されたヒット数
        blow_count (int): 入力されたブロー数

    Returns:
        list: 絞り込まれた候補の新しいリスト
    """
    narrowed_candidates = [
        candidate for candidate in candidates if check(candidate, guess, hit_count, blow_count)
    ]
    return narrowed_candidates

def narrowdown_shuffle(candidates, guess, hit_count, blow_count):
    """
    ヒット数とブロー数に基づいて候補のリストを絞り込みます。

    Args:
        candidates (list): 現在の候補のリスト
        guess (int): 予想した数字
        hit_count (int): 入力されたヒット数
        blow_count (int): 入力されたブロー数

    Returns:
        list: 絞り込まれた候補の新しいリスト
    """
    narrowed_candidates = [
        candidate for candidate in candidates if check_shuffle(candidate, guess, hit_count, blow_count)
    ]
    return narrowed_candidates

def main():
    candidates = initial_count()
    print(candidates)
    guess = candidates[0][0] if candidates and candidates[0] else -1  # 最初の予想は最初の候補

    hit_count = 0
    blow_count = 0
    turns = 0

    while hit_count != 4:
        turns += 1
        print(f"Turn:{turns}")
        print(f"Guess: {guess:04d}")  # 4桁でゼロ埋めして表示
        hit_count = int(input("Enter hit counts! = "))
        blow_count = int(input("Enter blow counts! = "))
        print()

        candidates[0] = narrowdown(candidates[0], guess, hit_count, blow_count)
        candidates[1] = narrowdown_shuffle(candidates[1], guess, hit_count, blow_count)
        print(candidates[0])
        print(candidates[1])
    #     print("候補の数", len(candidates[0]))
    #     # いずれかの候補リストが空になったら終了
    #     if not any(candidates):
    #         print("候補がなくなりました。入力が間違っている可能性があります。")
    #         break

    #     # 次の予想は残りの候補の中で最も小さい数字（最初のリストから取得）
    #     guess = candidates[0][0] if candidates[0] else -1

    # if hit_count == 4:
    #     print(f"needed turns: {turns}")

if __name__ == "__main__":
    main()