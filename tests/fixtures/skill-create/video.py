from pathlib import Path
import cv2


def extract(video, output):
    output = Path(output)
    output.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(video)
    index = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if index % 12 == 0:
                cv2.imwrite(str(output / f"frame_{index}.jpg"), frame)
            index += 1
    finally:
        cap.release()
