import cv2
from pathlib import Path
import json
import time

ROOT = Path("C:/Users/felip/Desktop/prototipo/source/images/stitcher")
PROCESSED = Path("C:/Users/felip/Desktop/stitcher_test/data")
LIMIT = 10

def send_to_stitcher(images: list()) -> tuple():
    """send the list of images to OpenCV Stitcher"""
    # print("Iniciando Stitching...")
    stitcher = cv2.Stitcher_create(cv2.Stitcher_SCANS)
    stitcher.setPanoConfidenceThresh(0.7)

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
    return None


def stitch_images_grid(images, num_rows, num_columns):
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
                send_to_stitcher(column_frames),
                cv2.ROTATE_90_COUNTERCLOCKWISE  
            )
        )

    final_image = send_to_stitcher(merged_columns)
    if final_image is not None:
        return final_image
    return None


def run():
    raw_data = {}
    final_data = {}
    paths = sorted(
        (p for p in ROOT.iterdir() if p.is_dir()),
        key=lambda p: int(p.name)
    )

    for k, path in enumerate(paths):
        if k == LIMIT:
            break

        images = []
        image_paths = sorted(
            (i for i in path.iterdir() if i.is_file and i.suffix == '.jpg'),
            key=lambda i: int(i.name.split('.')[0])
        )

        with open(path / 'dados.json', 'r', encoding='utf-8') as file:
            data = json.load(file)
            print(data)
            num_rows = data['num-rows']
            num_columns = data['num-columns']
            img_id = data['id']
        print(
            "###########################################\n"
            f"ID {img_id}\n"
        )

        for image_path in image_paths:
            start = time.perf_counter()
            image = cv2.imread(str(image_path))
            width = (image.shape[1] * 0.3)
            height = (image.shape[0] * 0.3)
            image = cv2.resize(src=image, dsize=(int(width), int(height)))
            # cropped_image = cv2.rotate(src=cropped_image, rotateCode=cv2.ROTATE_180)
            images.append(image)

        result = stitch_images_grid(images, num_rows, num_columns)
        duration = time.perf_counter() - start
        raw_data['duration'] = duration
        print(f"Duração: {duration}")
    
        if not result.any():
            raw_data[img_id]["status"] = "error"
            print(f"------ FALHOU :( -------")
        else:
            raw_data["status"] = "success"
            final_data[img_id] = raw_data
            print("success")
        


run()