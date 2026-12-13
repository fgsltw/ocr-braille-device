def main():
    from braille_reader.braille import text_to_braille
    from braille_reader.display import ServoDisplay, render_cell
    from braille_reader import config

    try:
        while True:
            text = input("한글 입력 (빈칸 Enter로 종료) > ").strip()
            if not text:
                break
            result = text_to_braille(text, config.BRAILLE_ABBREVIATIONS)
            if result.skipped:
                print("지원하지 않는 문자:", result.skipped)
                continue
            cells = result.cells
            print("".join(c.unicode for c in cells))
            blocked = [c.source for c in cells if 5 in c.raised]
            if blocked:
                print("5번 점이 필요해 화면에만 표시합니다:", *blocked)
                continue
            display = ServoDisplay()
            try:
                for i, c in enumerate(cells, 1):
                    print(f"{i}/{len(cells)} {c.source} {c.unicode}")
                    print(render_cell(c.mask))
                    display.show(c.mask)
                    if input("Enter 다음 / q 중단 > ").strip() == "q":
                        break
            finally:
                display.close()
    except (KeyboardInterrupt, EOFError):
        print("종료")


if __name__ == "__main__":
    main()
