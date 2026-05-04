import os 
from datetime import datetime
import cv2
from pathlib import Path
import json
import time

ROOT = Path("C:/Users/felip/Desktop/prototipo/source/images/stitcher")
PROCESSED = Path("data")
LIMIT = 5
STITCHER_CONFIDENCE = 0.6
FRAME_COMPRESSION = 0.3


class Handler:
    def __init__(self):
        self.error = False
    
    def set(self):
        self.error = True


def send_to_stitcher(images: list(), handler) -> tuple():
    """send the list of images to OpenCV Stitcher"""
    # print("Iniciando Stitching...)
    stitcher = cv2.Stitcher_create(cv2.Stitcher_SCANS)
    stitcher.setPanoConfidenceThresh(STITCHER_CONFIDENCE)

    # try to merge
    (status, output) = stitcher.stitch(images)

    # verify the result
    if status == cv2.Stitcher_OK:
        # print("Sucesso! Imagem gerada.")
        # show_generated_image(output)
        return output

    # Common error codes:
    # 1 = Needs more images (or didn't find enough overlap)
    # 2 = Homography error
    # 3 = Camera incorrectly configured
    # print(f"Falha no Stitching. Código de erro: {status}")
    handler.set()
    return None


def stitch_images_grid(images, num_rows, num_columns, handler):
    """Separate the images grid and send to the Stitcher"""
    merged_columns = []

    # separates the images by columns
    for column in range(num_columns):
        index = 0
        column_frames = []

        # travel the image list in zigzag, like the camera
        for row in range(num_rows):

            # travel from left to right
            if (row % 2 == 0):
                index = row * num_columns + column

            # travel from right to left
            else:
                index = num_columns * (1 + row) - column - 1

            # save the rotated image
            column_frames.append(
                cv2.rotate(images[index], cv2.ROTATE_90_CLOCKWISE)
            )
        
        # send each column to the Stitcher
        # print(f"COLUNA {column}")
        merged_columns.insert(0,
            cv2.rotate(
                send_to_stitcher(column_frames, handler),
                cv2.ROTATE_90_COUNTERCLOCKWISE  
            )
        )
    final_image = send_to_stitcher(merged_columns, handler)
    if final_image is not None:
        return final_image
    return None


def run():
    raw_data = {}
    final_data = {}
    data_path = PROCESSED / datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    os.makedirs(name=data_path, exist_ok=True)

    # Get images path
    paths = sorted(
        (p for p in ROOT.iterdir() if p.is_dir()),
        key=lambda p: int(p.name)
    )

    # Analyse each image_path
    for k, path in enumerate(paths):
        if k == LIMIT:
            break
        image_paths = sorted(
            (i for i in path.iterdir() if i.is_file and i.suffix == '.jpg'),
            key=lambda i: int(i.name.split('.')[0])
        )
        with open(path / 'dados.json', 'r', encoding='utf-8') as file:
            data = json.load(file)
            num_rows = data['num-rows']
            num_columns = data['num-columns']
            img_id = data['id']

        # save images frames in a array
        images = []
        for image_path in image_paths:
            start = time.perf_counter()
            image = cv2.imread(str(image_path))
            width = (image.shape[1] * FRAME_COMPRESSION)
            height = (image.shape[0] * FRAME_COMPRESSION)
            image = cv2.resize(src=image, dsize=(int(width), int(height)))
            # cropped_image = cv2.rotate(src=cropped_image, rotateCode=cv2.ROTATE_180)
            images.append(image)

        # send images frames to the stitcher
        handler = Handler()
        stitched_image = stitch_images_grid(images, num_rows, num_columns, handler)
        if stitched_image.shape[0] < 1500 or stitched_image.shape[1] < 4500:
            handler.set()

        # get and save results
        duration = time.perf_counter() - start
        raw_data = {
            "duration": duration,
            "status": "error" if handler.error else "success",
            "stitcher_config": STITCHER_CONFIDENCE,
            "frame_compression": FRAME_COMPRESSION
        }
        
        final_data[img_id] = raw_data
        print(
            "###########################################\n"
            f"ID {img_id}\n"
            f"Duração: {duration}"
        )
        if handler.error:
            print(f"------ FALHOU :( -------")
            # continue
        
        result_path = data_path / "images" / f"ID-{img_id}"
        os.makedirs(result_path, exist_ok=True)
        if stitched_image.any():
            cv2.imwrite(str(result_path / f"Ovitrampa{img_id}_brute.png"), stitched_image)
        
        if not handler.error:
            print("success")
        
        target_w = 2456
        final_h = 863

        h, w = stitched_image.shape[:2]
        target_h = int(round(target_w / w * h))
        resized_image = cv2.resize(
            src=stitched_image,
            dsize=(target_w, target_h),
            interpolation=cv2.INTER_AREA
        )
        cropped_img = resized_image[-final_h:, :]
        cv2.imwrite(str(result_path / f"Ovitrampa{img_id}.png"), cropped_img)
 
    with open(data_path / 'data.json', 'w', encoding='utf-8') as file:
        json.dump(final_data, file)


run()
