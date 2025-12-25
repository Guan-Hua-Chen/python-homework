import pyautogui
import time
import os
from pyautogui import ImageNotFoundException

def find_and_click(confidence=0.8, interval=0.5, timeout=30):
    pyautogui.FAILSAFE = True

    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    IMG_DIR = os.path.join(BASE_DIR, "assets", "images", "png")

    OFFICAL_IMG = os.path.join(IMG_DIR, "offical_image.png")
    DOWNLOAD_IMG = os.path.join(IMG_DIR, "download_image.png")

    # print("开始自动点击流程")

    step = 1
    start_time = time.time()

    while True:
        # 超时保护
        if time.time() - start_time > timeout:
            print("流程超时，结束")
            break

        try:
            # 第一步
            if step == 1:
                location = pyautogui.locateOnScreen(
                    OFFICAL_IMG,
                    confidence=confidence
                )

                if location:
                    center = pyautogui.center(location)
                    pyautogui.moveTo(center.x, center.y, duration=0.2)
                    pyautogui.click()

                    # print("已点击 offical_img.png")
                    step = 2
                    time.sleep(1)

            # 第二步
            elif step == 2:
                location = pyautogui.locateOnScreen(
                    DOWNLOAD_IMG,
                    confidence=confidence
                )

                if location:
                    center = pyautogui.center(location)
                    pyautogui.moveTo(center.x, center.y, duration=0.2)
                    pyautogui.click()

                    # print("已点击 download_image.png")
                    break

        except ImageNotFoundException:
            # 没找到图片是正常情况，直接忽略
            pass

        time.sleep(interval)


if __name__ == "__main__":
    print("程序启动，3 秒后开始识别")
    time.sleep(3)

    find_and_click()