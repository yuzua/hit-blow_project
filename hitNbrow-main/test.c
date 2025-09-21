#include <stdio.h>

// 最初の候補となる数字の列挙
void initialCount(int candidates[], int *candidates_count) {
    for (int num = 0; num < 10000; num++) {
        int number = num;
        int flag = 1;
        int count[10] = {0}; // 各数字の登場回数

        for (int i = 0; i < 4; i++) {
            int digit = number % 10;
            if (count[digit] > 0) {
                flag = 0;
                break;
            }
            count[digit]++;
            number /= 10;
        }

        if (flag) {
            candidates[*candidates_count] = num;
            (*candidates_count)++;
        }
    }
}

// 予想した数字と残りの候補の任意の数字のヒット数とブロー数が一致するか確認する関数
int check(int candidate, int guess, const int hit_count, const int blow_count) {
    int hits = 0, blows = 0; // 予想した数字とのヒット及びブロー数

    // 簡単のため、各桁の数字を配列に入れる。
    int cand[4], gss[4];

    for (int i = 3; i >= 0; i--) {
        gss[i] = guess % 10;
        cand[i] = candidate % 10;
        guess /= 10;
        candidate /= 10;
    }

    // ヒット数を数える
    for (int i = 0; i < 4; i++) {
        if (gss[i] == cand[i])
            hits++;
    }

    // ブロー数を数える
    for (int i = 0; i < 4; i++) {
        for (int j = 0; j < 4; j++) {
            if (i == j)
                continue;
            if (gss[i] == cand[j])
                blows++;
        }
    }

    if((hits == hit_count) && (blows == blow_count))
        return 1;
    else 
        return 0;
}

// ヒット数とブロー数から候補を絞り込む関数
void narrowdown(int candidates[], int *candidates_count, const int guess,
                const int hit_count, const int blow_count) {
    int narrowed_candidates[10000]; // ヒット数とブロー数から計算した残りの候補を入れる
    int narrowed_candidates_count = 0; // 上の個数

    for (int i = 0; i < *candidates_count; i++) {
        if (check(candidates[i], guess, hit_count, blow_count) == 1) { // ヒット数とブロー数が一致しているか
            // していたら残りの候補に入れる
            narrowed_candidates[narrowed_candidates_count] = candidates[i];
            narrowed_candidates_count++;
        }
    }

    for (int i = 0; i < narrowed_candidates_count; i++) {
        candidates[i] = narrowed_candidates[i];
    }
    *candidates_count = narrowed_candidates_count;
}

int main() {
    int candidates[10000];    // 残りの候補
    int candidates_count = 0; // 残りの候補数

    initialCount(candidates, &candidates_count);

    int guess = candidates[0]; // 今回は候補の中から1番小さい数字を選び、予想とする
    int hit_count = 0, blow_count = 0;
    int turns = 0;

    while (hit_count != 4) {
        turns++;
        // printf("候補数: %d\n", candidates_count);
        printf("Turn:%d\nGuess: %04d\n", turns, guess); // 予想した数字を出力
        printf("Enter hit counts! = ");
        scanf("%d", &hit_count); // ヒット数を受け取る
        printf("Enter blow counts! = ");
        scanf("%d", &blow_count); // ブロー数を受け取る
        printf("\n");

        narrowdown(candidates, &candidates_count, guess, hit_count, blow_count);
        guess = candidates[0]; // 候補の中から1番小さい数字を選び、予想とする
    }

    printf("needed turns: %d\n", turns);
    return 0;
}
