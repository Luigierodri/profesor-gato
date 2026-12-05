# -*- coding: utf-8 -*-
"""Repara los PNG de pose: rellena huecos transparentes DENTRO del personaje (inpainting) y borra
restos sueltos (nombre de archivo, columnas de 1 px). No toca los originales: usa caché en memoria."""
import numpy as np, cv2


def reparar_alpha(a, k=21):
    m = (a[:, :, 3] > 40).astype(np.uint8) * 255
    # quedarse con el componente principal (borra textos/rayas sueltas)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        keep = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 300])
        m = np.where(keep, 255, 0).astype(np.uint8)
    mc = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    ff = mc.copy(); h, w = m.shape
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 128)
    dentro = (ff != 128)
    # el cierre grande engorda el contorno: limitarlo al contorno original dilatado 2 px
    hole = (dentro & (a[:, :, 3] <= 200)).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(a[:, :, :3]), hole, 5, cv2.INPAINT_TELEA)
    b = a.copy()
    b[:, :, :3] = np.where(hole[..., None] > 0, rgb, a[:, :, :3])
    b[:, :, 3] = np.where(dentro, 255, 0).astype(np.uint8)
    b[:, :, 3] = cv2.GaussianBlur(b[:, :, 3], (3, 3), 0)
    return b
