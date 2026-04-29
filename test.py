import cv2
import sys

# Lista de imagens
# images = [f"frames0-7/zrame_{(i+1):02d}.jpg" for i in range(2)]
images = ["1.jpg", "2.jpg"]
#images = images[::-1]
imgs = []

print("Carregando imagens...")
for img_name in images:
    img = cv2.imread(img_name)
    # img = cv2.resize(img,(0,0),fx=0.4,fy=0.4)
    cv2.imshow("AAA", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    if img is None:
        print(f"ERRO: Não consegui ler a imagem {img_name}")
        sys.exit()
    imgs.append(img)

print("Iniciando Stitching...")

# MODO SCANS: Essencial para objetos planos/scanners/microscópios
stitcher = cv2.Stitcher_create(cv2.Stitcher_SCANS)

# Tenta juntar
(status, output) = stitcher.stitch(imgs)

if status == cv2.Stitcher_OK:
    print("Sucesso! Imagem gerada.")
    cv2.imshow('Resultado Final', output)

    # O waitKey é OBRIGATÓRIO para a janela não travar
    # 0 significa: espere infinitamente até eu apertar uma tecla
    cv2.waitKey(0)
    cv2.destroyAllWindows()
else:
    # Códigos de erro comuns:
    # 1 = Precisa de mais imagens (ou não achou sobreposição suficiente)
    # 2 = Erro de homografia
    # 3 = Câmera mal configurada
    print(f"Falha no Stitching. Código de erro: {status}")
    print("DICA: Verifique se as imagens têm sobreposição (overlap) entre elas.")