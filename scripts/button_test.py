def main():
    from gpiozero import Button
    from signal import pause

    devices = []
    try:
        for name, pin in (("노랑 - 촬영",17), ("빨강 - 다음",27), ("파랑 - 이전",22), ("초록 - 처음",23)):
            btn = Button(pin, pull_up=True, bounce_time=0.1)
            devices.append(btn)
            btn.when_pressed = lambda n=name: print(n, "눌림", flush=True)
            btn.when_released = lambda n=name: print(n, "떼짐", flush=True)
        print("버튼 테스트 시작! 종료는 Ctrl+C")
        pause()
    except KeyboardInterrupt:
        print("테스트 종료")
    finally:
        for btn in devices:
            btn.close()


if __name__ == "__main__":
    main()
