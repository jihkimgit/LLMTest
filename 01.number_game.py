#!/usr/bin/env python3
import random


def play():
    number = random.randint(1, 100)
    attempts = 0
    print("1부터 100 사이의 숫자를 맞춰보세요! (종료하려면 'exit' 입력)")
    while True:
        try:
            guess = input("추측: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n게임 종료. 정답은 {number}였습니다.")
            break
        if guess.lower() in ("exit", "quit"):
            print(f"게임 종료. 정답은 {number}였습니다.")
            break
        if not guess.isdigit():
            print("유효한 숫자를 입력하세요.")
            continue
        attempts += 1
        g = int(guess)
        if g < 1 or g > 100:
            print("숫자는 1에서 100 사이여야 합니다.")
            continue
        if g == number:
            print(f"정답! {attempts}번 만에 맞추셨습니다.")
            break
        elif g < number:
            print("더 큽니다.")
        else:
            print("더 작습니다.")


if __name__ == "__main__":
    while True:
        play()
        try:
            again = input("다시 하시겠습니까? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n게임 종료. 안녕!")
            break
        if again not in ("y", "yes"):
            print("게임 종료. 안녕!")
            break
