import cv2
import sys

def stitch_images(imagens):
    """Combina as imagens da lista pelo OpenCV Stitcher."""
    print("Iniciando Stitching...", type(imagens[0]))

    # MODO SCANS: Essencial para objetos planos/scanners/microscópios
    stitcher = cv2.Stitcher_create(cv2.Stitcher_SCANS)

    # Tenta juntar
    (status, output) = stitcher.stitch(imagens)

    if status == cv2.Stitcher_OK:
        print("Sucesso! Imagem gerada.")
        out = cv2.resize(output,(0,0),fx=0.4,fy=0.4)
        cv2.imshow('Resultado Final', out)

        # O waitKey é OBRIGATÓRIO para a janela não travar
        # 0 significa: espere infinitamente até eu apertar uma tecla
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        return output

    # Códigos de erro comuns:
    # 1 = Precisa de mais imagens (ou não achou sobreposição suficiente)
    # 2 = Erro de homografia
    # 3 = Câmera mal configurada
    print(f"Falha no Stitching. Código de erro: {status}")
    print("DICA: Verifique se as imagens têm sobreposição (overlap) entre elas.")
    return None


imgs = [f"frames0-7/zrame_{i:02d}.jpg" for i in range(54)]
num_linhas = 6
num_colunas = 9
images = []
indices = []

print("Carregando imagens...")
for img_name in imgs:
    img = cv2.imread(img_name)
    if img is None:
        print(f"ERRO: Não consegui ler a imagem {img_name}")
        sys.exit()
    images.append(img)

"""Usa o OpenCV Panorama Stitching para combinar as imagens"""
total_imagens = []
linhas_montadas = []

# Separa cada linha em uma lista separada e ordenada
for linha in range(num_linhas):
    frames_da_linha = []

    # Salva as imagens da linha
    for coluna in range(num_colunas):
        indice = num_colunas * linha + coluna
        #indices.append(indice)
        frames_da_linha.append(images[indice])
        #cv2.imshow(f"{indice}", images[indice])
        #cv2.waitKey(0)
        #cv2.destroyAllWindows()

    # Inverte as linhas tiradas da direita para esquerda
    if linha % 2 == 0:
        frames_da_linha.reverse()

    # Salva o array em total_imagens
    total_imagens.append(frames_da_linha)

# Manda as linhas de imagens para o stitcher
for k, linha in enumerate(total_imagens):
    print(f"Linha {k}")
    linhas_montadas.append(stitch_images(linha))

# Rotaciona as linhas e manda elas para o stitcher
print("JUNTANDO LINHAS")
for key, img in enumerate(linhas_montadas):
    linhas_montadas[key] = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)

resultado = stitch_images(linhas_montadas)
resultado_final = cv2.rotate(resultado, cv2.ROTATE_90_COUNTERCLOCKWISE)
cv2.imshow(resultado_final)
