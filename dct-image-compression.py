# -----------------------
# TP2 DCT & DCTI
# HARROUCHE BASMA
# BOUNAHAT HADJER
# -----------------------
import numpy as np
import cv2
import time
import tkinter as tk
from tkinter import filedialog, Toplevel
from PIL import Image, ImageTk

# ================= DCT FORMULA
def dct_formula(block):
    N = 8
    F = np.zeros((N, N))
    for u in range(N):
        for v in range(N):
            sum_val = 0
            for x in range(N):
                for y in range(N):
                    sum_val += block[x, y] * \
                        np.cos((2*x+1)*u*np.pi/(16)) * \
                        np.cos((2*y+1)*v*np.pi/(16))
            Cu = np.sqrt(1/8) if u == 0 else np.sqrt(2/8)
            Cv = np.sqrt(1/8) if v == 0 else np.sqrt(2/8)
            F[u, v] = Cu * Cv * sum_val
    return F

def idct_formula(F):
    N = 8
    f = np.zeros((N, N))
    for x in range(N):
        for y in range(N):
            sum_val = 0
            for u in range(N):
                for v in range(N):
                    Cu = np.sqrt(1/8) if u == 0 else np.sqrt(2/8)
                    Cv = np.sqrt(1/8) if v == 0 else np.sqrt(2/8)
                    sum_val += Cu * Cv * F[u, v] * \
                        np.cos((2*x+1)*u*np.pi/(16)) * \
                        np.cos((2*y+1)*v*np.pi/(16))
            f[x, y] = sum_val
    return f

# ================= MATRIX
def create_dct_matrix():
    C = np.zeros((8, 8))
    for u in range(8):
        for x in range(8):
            if u == 0:
                C[u, x] = np.sqrt(1/8)
            else:
                C[u, x] = np.sqrt(2/8) * np.cos((2*x+1)*u*np.pi/16)
    return C

C = create_dct_matrix()

def dct_matrix(block):
    return C @ block @ C.T

def idct_matrix(F):
    return C.T @ F @ C

# ================= PSNR
def psnr(original, reconstructed):
    mse = np.mean((original - reconstructed) ** 2)
    if mse == 0:
        return 100
    return 20 * np.log10(255.0 / np.sqrt(mse))

# ================= APPLY BLOCKS
def apply_blocks(img, func):
    h, w = img.shape
    out = np.zeros_like(img)
    for i in range(0, h, 8):
        for j in range(0, w, 8):
            block = img[i:i+8, j:j+8]
            out[i:i+8, j:j+8] = func(block)
    return out



class App:
    def __init__(self, root):
        self.root = root
        self.root.title("DCT JPEG STYLE")
        self.root.geometry("600x500")

        self.img = None
        self.F1 = None
        self.F2 = None

        # ===== SCROLL =====
        main_frame = tk.Frame(root)
        main_frame.pack(fill="both", expand=1)

        canvas = tk.Canvas(main_frame)
        canvas.pack(side="left", fill="both", expand=1)

        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        self.second_frame = tk.Frame(canvas)
        canvas.create_window((0, 0), window=self.second_frame, anchor="nw")

        # ===== CONTENT =====
        tk.Button(self.second_frame, text="Load Image", command=self.load).pack(pady=10)

        self.panel = tk.Label(self.second_frame)
        self.panel.pack(pady=10)

        tk.Button(self.second_frame, text="Apply DCT", command=self.dct).pack(pady=5)
        tk.Button(self.second_frame, text="Apply IDCT + PSNR", command=self.idct).pack(pady=5)

        # ===== MOUSE SCROLL =====
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
    def load(self):
        path = filedialog.askopenfilename()
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        h, w = img.shape
        img = img[:h - h % 8, :w - w % 8]
        # img = cv2.resize(img, (128, 128)) make dimensions divisible by 8 if it take long time just make the tow line befor this a comment and then delet comment from that
        self.img = img.astype(float)
        self.show(self.img, self.panel)

    def dct(self):
        t1 = time.time()
        self.F1 = apply_blocks(self.img, dct_formula)
        t2 = time.time()

        t3 = time.time()
        self.F2 = apply_blocks(self.img, dct_matrix)
        t4 = time.time()

        win = Toplevel(self.root)
        win.title("DCT RESULT")

        faster = "Matrix ✅" if (t4-t3) < (t2-t1) else "Formula ❌"

        tk.Label(win, text=f"""
Formula: {t2-t1:.3f}s
Matrix: {t4-t3:.3f}s

Best: {faster}
""").pack()

    def idct(self):
        rec1 = apply_blocks(self.F1, idct_formula)
        rec2 = apply_blocks(self.F2, idct_matrix)

        p1 = psnr(self.img, rec1)
        p2 = psnr(self.img, rec2)

        win = Toplevel(self.root)

        p1_img = tk.Label(win)
        p1_img.pack(side="left")

        p2_img = tk.Label(win)
        p2_img.pack(side="right")

        self.show(rec1, p1_img)
        self.show(rec2, p2_img)

        tk.Label(win, text=f"""
PSNR Formula: {p1:.2f}
PSNR Matrix: {p2:.2f}
""").pack()

    def show(self, img, panel):
        img = np.clip(img, 0, 255).astype(np.uint8)
        img = Image.fromarray(img)
        img = ImageTk.PhotoImage(img)
        panel.config(image=img)
        panel.image = img

# ================= RUN =================
root = tk.Tk()
app = App(root)
root.mainloop()