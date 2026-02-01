import cv2
import numpy as np
import customtkinter as ctk
from PIL import Image, ImageTk
from tkinter import filedialog, messagebox
import os

# --- إعدادات الواجهة العامة ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")


class RoyalMasterpieceFinal(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. إعداد النافذة الرئيسية
        self.title("ROYAL SMART BEAUTY 2026 ✨ ULTIMATE EDITION")
        self.geometry("1300x850")
        self.configure(fg_color="#1a1a1b")

        # 2. متغيرات النظام
        self.cap = None
        self.current_processed_img = None
        self.original_static_img = None
        self.assets_path = "assets"
        self.sticker_images = {}
        self.is_camera_mode = False

        # تحميل مصنف الوجه
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

        # 3. تحميل الصور (الملصقات)
        self.sticker_names = [
            "Sunglasses.png", "Mustache.png", "Crown.png", "Graduation Cap.png",
            "Beard.png", "Necklace.png", "Hat.png", "Cat Ears.png",
            "Rabbit Ears.png", "Mask.png", "Deer Antlers.png", "Nose.png",
            "Medical Mask.png", "tog.png"
        ]
        self.load_assets()

        # 4. بناء الواجهة
        self.setup_ui()

    def load_assets(self):
        if not os.path.exists(self.assets_path):
            try:
                os.makedirs(self.assets_path)
                print(f"✅ تم إنشاء مجلد {self.assets_path}")
            except Exception as e:
                print(f"⚠️ خطأ في إنشاء المجلد: {e}")

        print("--- 🎨 بدء تحميل الملصقات ---")
        for name in self.sticker_names:
            path = os.path.join(self.assets_path, name)
            if os.path.exists(path):
                try:
                    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
                    if img is not None:
                        self.sticker_images[name] = img
                        print(f"✅ تم تحميل: {name} - الأبعاد: {img.shape}")
                    else:
                        print(f"⚠️ ملف تالف: {name}")
                except Exception as e:
                    print(f"❌ خطأ في تحميل {name}: {e}")
            else:
                print(f"❌ غير موجود: {name}")

    def setup_ui(self):
        # --- العنوان ---
        self.header = ctk.CTkLabel(self, text="✨ ROYAL BEAUTY 2026 - ULTIMATE ✨",
                                   font=("Impact", 38), text_color="#b196ff")
        self.header.pack(pady=8)

        # --- الحاوية الرئيسية ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(expand=True, fill="both", padx=15, pady=8)

        # --- القائمة الجانبية ---
        self.sidebar = ctk.CTkScrollableFrame(self.main_container, width=280,
                                              label_text="🎨 الفلاتر الاحترافية",
                                              label_font=("Arial", 17, "bold"),
                                              label_fg_color="#2c2c2e")
        self.sidebar.pack(side="left", fill="y", padx=8, pady=5)

        # --- منطقة العرض ---
        self.video_frame = ctk.CTkFrame(self.main_container, fg_color="black", corner_radius=20)
        self.video_frame.pack(side="left", expand=True, fill="both", padx=8)

        self.video_display = ctk.CTkLabel(self.video_frame, text="📷 اختر صورة أو شغل الكاميرا",
                                          font=("Arial", 22), text_color="gray")
        self.video_display.pack(expand=True, fill="both")

        # --- إنشاء الفلاتر ---
        self.filters_vars = {}

        # ✅ 24 فلتر احترافي مقسمة لفئات
        filter_categories = [
            ("🌟 فلاتر الجمال", [
                "Smooth ✨", "Pink Glow 💗", "Golden Skin 🌟", "Porcelain 🎀"
            ]),
            ("🎨 فلاتر الألوان", [
                "Sepia 🍂", "Cool Blue ❄️", "Warm Sunset 🌅", "Vintage 📷",
                "Black & White 🎬", "High Contrast ⚡"
            ]),
            ("✨ التأثيرات", [
                "Bright ☀️", "Soft Glow 🌙", "Sharpen 🔪", "Blur 🌫️",
                "Sketch ✏️", "Oil Painting 🎨", "Cartoon 🖼️"
            ]),
            ("🔮 فلاتر خاصة", [
                "Invert 🔄", "HDR 📸", "Glamour ✨", "Dreamy 💭",
                "Neon 💡", "Retro 📺"
            ])
        ]

        for category_name, filters in filter_categories:
            # عنوان الفئة
            category_label = ctk.CTkLabel(self.sidebar, text=category_name,
                                          font=("Arial", 15, "bold"),
                                          text_color="#b196ff")
            category_label.pack(pady=(12, 5), padx=5, anchor="w")

            # الفلاتر
            for filter_name in filters:
                var = ctk.BooleanVar(value=False)
                cb = ctk.CTkCheckBox(self.sidebar, text=filter_name,
                                     variable=var,
                                     font=("Arial", 13),
                                     text_color="white",
                                     hover_color="#b196ff",
                                     fg_color="#8A2BE2",
                                     command=self.on_filter_change)
                cb.pack(pady=3, padx=15, anchor="w")
                self.filters_vars[filter_name] = var

        # --- الملصقات ---
        stickers_label = ctk.CTkLabel(self.sidebar, text="🎭 الملصقات",
                                      font=("Arial", 15, "bold"),
                                      text_color="#b196ff")
        stickers_label.pack(pady=(12, 5), padx=5, anchor="w")

        for name in self.sticker_names:
            var = ctk.BooleanVar(value=False)
            cb = ctk.CTkCheckBox(self.sidebar, text=name.replace('.png', ''),
                                 variable=var,
                                 font=("Arial", 13),
                                 text_color="white",
                                 hover_color="#b196ff",
                                 fg_color="#FF1493",
                                 command=self.on_filter_change)
            cb.pack(pady=3, padx=15, anchor="w")
            self.filters_vars[name] = var

        # --- أزرار التحكم ---
        self.controls_frame = ctk.CTkFrame(self, fg_color="#2c2c2e", height=75)
        self.controls_frame.pack(side="bottom", fill="x", pady=8, padx=15)

        btn_config = {"font": ("Arial", 15, "bold"), "height": 38, "corner_radius": 10}

        self.btn_cam = ctk.CTkButton(self.controls_frame, text="📷 تشغيل الكاميرا",
                                     command=self.toggle_camera, fg_color="#4CAF50", **btn_config)
        self.btn_cam.pack(side="left", padx=15, expand=True)

        self.btn_load = ctk.CTkButton(self.controls_frame, text="📂 تحميل صورة",
                                      command=self.load_image_file, fg_color="#2196F3", **btn_config)
        self.btn_load.pack(side="left", padx=15, expand=True)

        self.btn_save = ctk.CTkButton(self.controls_frame, text="💾 حفظ النتيجة",
                                      command=self.save_result, fg_color="#9C27B0", **btn_config)
        self.btn_save.pack(side="left", padx=15, expand=True)

        # زر إعادة تعيين الفلاتر
        self.btn_reset = ctk.CTkButton(self.controls_frame, text="🔄 إعادة تعيين",
                                       command=self.reset_filters, fg_color="#FF5722", **btn_config)
        self.btn_reset.pack(side="left", padx=15, expand=True)

    def on_filter_change(self):
        #✅ تحديث فوري عند تغيير الفلاتر
        print("🔄 تغيير في الفلاتر...")
        if not self.is_camera_mode and hasattr(self, 'original_static_img') and self.original_static_img is not None:
            self.apply_filters_to_static()

    def reset_filters(self):
        #إعادة تعيين جميع الفلاتر
        for var in self.filters_vars.values():
            var.set(False)
        self.on_filter_change()

    # =========================================================
    # دالة المعالجة الرئيسية - 24 فلتر
    # =========================================================
    def process_frame(self, frame):
        #معالجة الإطار بجميع الفلاتر المحددة
        try:
            processed = frame.copy()

            # --- 1. الفلاتر العامة ---

            # Bright
            if self.filters_vars.get("Bright ☀️", ctk.BooleanVar()).get():
                processed = cv2.convertScaleAbs(processed, alpha=1.3, beta=35)

            # Sepia
            if self.filters_vars.get("Sepia 🍂", ctk.BooleanVar()).get():
                kernel = np.array([[0.272, 0.534, 0.131],
                                   [0.349, 0.686, 0.168],
                                   [0.393, 0.769, 0.189]])
                processed = cv2.transform(processed, kernel)
                processed = np.clip(processed, 0, 255).astype(np.uint8)

            # Cool Blue
            if self.filters_vars.get("Cool Blue ❄️", ctk.BooleanVar()).get():
                processed[:, :, 0] = np.clip(processed[:, :, 0] * 1.3, 0, 255)
                processed[:, :, 2] = np.clip(processed[:, :, 2] * 0.85, 0, 255)

            # Warm Sunset
            if self.filters_vars.get("Warm Sunset 🌅", ctk.BooleanVar()).get():
                processed[:, :, 0] = np.clip(processed[:, :, 0] * 0.8, 0, 255)
                processed[:, :, 2] = np.clip(processed[:, :, 2] * 1.25, 0, 255)

            # Vintage
            if self.filters_vars.get("Vintage 📷", ctk.BooleanVar()).get():
                processed = cv2.GaussianBlur(processed, (3, 3), 0)
                processed[:, :, 0] = np.clip(processed[:, :, 0] * 1.1, 0, 255)
                processed[:, :, 1] = np.clip(processed[:, :, 1] * 1.05, 0, 255)
                processed[:, :, 2] = np.clip(processed[:, :, 2] * 0.95, 0, 255)

            # Black & White
            if self.filters_vars.get("Black & White 🎬", ctk.BooleanVar()).get():
                gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
                processed = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

            # High Contrast
            if self.filters_vars.get("High Contrast ⚡", ctk.BooleanVar()).get():
                processed = cv2.convertScaleAbs(processed, alpha=1.5, beta=0)

            # Invert
            if self.filters_vars.get("Invert 🔄", ctk.BooleanVar()).get():
                processed = cv2.bitwise_not(processed)

            # Blur
            if self.filters_vars.get("Blur 🌫️", ctk.BooleanVar()).get():
                processed = cv2.GaussianBlur(processed, (21, 21), 0)

            # Sharpen
            if self.filters_vars.get("Sharpen 🔪", ctk.BooleanVar()).get():
                kernel_sharp = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
                processed = cv2.filter2D(processed, -1, kernel_sharp)

            # Sketch
            if self.filters_vars.get("Sketch ✏️", ctk.BooleanVar()).get():
                gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
                inv = cv2.bitwise_not(gray)
                blur_inv = cv2.GaussianBlur(inv, (21, 21), 0)
                sketch = cv2.divide(gray, 255 - blur_inv, scale=256)
                processed = cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)

            # Oil Painting
            if self.filters_vars.get("Oil Painting 🎨", ctk.BooleanVar()).get():
                processed = cv2.bilateralFilter(processed, 9, 75, 75)
                processed = cv2.edgePreservingFilter(processed, flags=1, sigma_s=60, sigma_r=0.4)

            # Cartoon
            if self.filters_vars.get("Cartoon 🖼️", ctk.BooleanVar()).get():
                gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
                gray = cv2.medianBlur(gray, 5)
                edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                              cv2.THRESH_BINARY, 9, 9)
                color = cv2.bilateralFilter(processed, 9, 250, 250)
                processed = cv2.bitwise_and(color, color, mask=edges)

            # HDR Effect
            if self.filters_vars.get("HDR 📸", ctk.BooleanVar()).get():
                hdr = cv2.detailEnhance(processed, sigma_s=12, sigma_r=0.15)
                processed = cv2.addWeighted(processed, 0.5, hdr, 0.5, 0)

            # Soft Glow
            if self.filters_vars.get("Soft Glow 🌙", ctk.BooleanVar()).get():
                blur = cv2.GaussianBlur(processed, (15, 15), 0)
                processed = cv2.addWeighted(processed, 0.7, blur, 0.3, 0)

            # Neon
            if self.filters_vars.get("Neon 💡", ctk.BooleanVar()).get():
                processed = cv2.convertScaleAbs(processed, alpha=1.5, beta=50)
                processed[:, :, 0] = np.clip(processed[:, :, 0] * 1.2, 0, 255)
                processed[:, :, 1] = np.clip(processed[:, :, 1] * 1.3, 0, 255)

            # Retro
            if self.filters_vars.get("Retro 📺", ctk.BooleanVar()).get():
                noise = np.random.normal(0, 10, processed.shape).astype(np.uint8)
                processed = cv2.add(processed, noise)
                processed[:, :, 1] = np.clip(processed[:, :, 1] * 0.9, 0, 255)

            # Dreamy
            if self.filters_vars.get("Dreamy 💭", ctk.BooleanVar()).get():
                blur = cv2.GaussianBlur(processed, (25, 25), 0)
                processed = cv2.addWeighted(processed, 0.6, blur, 0.4, 10)

            # --- 2. فلاتر الوجه ---
            gray_frame = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray_frame, scaleFactor=1.1,
                                                       minNeighbors=4, minSize=(40, 40))

            for (x, y, w, h) in faces:
                # Smooth / Beauty
                if self.filters_vars.get("Smooth ✨", ctk.BooleanVar()).get():
                    face_roi = processed[y:y + h, x:x + w]
                    if face_roi.size > 0:
                        smoothed = cv2.bilateralFilter(face_roi, 11, 90, 90)
                        processed[y:y + h, x:x + w] = cv2.addWeighted(face_roi, 0.15, smoothed, 0.85, 0)

                # Pink Glow
                if self.filters_vars.get("Pink Glow 💗", ctk.BooleanVar()).get():
                    face_roi = processed[y:y + h, x:x + w].copy()
                    if face_roi.size > 0:
                        face_roi[:, :, 0] = np.clip(face_roi[:, :, 0] * 1.2, 0, 255)
                        face_roi[:, :, 1] = np.clip(face_roi[:, :, 1] * 0.75, 0, 255)
                        face_roi[:, :, 2] = np.clip(face_roi[:, :, 2] * 1.25, 0, 255)
                        pink_overlay = np.zeros_like(face_roi)
                        pink_overlay[:, :] = [200, 100, 255]
                        face_roi = cv2.addWeighted(face_roi, 0.82, pink_overlay, 0.18, 0)
                        processed[y:y + h, x:x + w] = face_roi

                # Golden Skin
                if self.filters_vars.get("Golden Skin 🌟", ctk.BooleanVar()).get():
                    face_roi = processed[y:y + h, x:x + w].copy()
                    if face_roi.size > 0:
                        face_roi[:, :, 0] = np.clip(face_roi[:, :, 0] * 0.85, 0, 255)
                        face_roi[:, :, 1] = np.clip(face_roi[:, :, 1] * 1.1, 0, 255)
                        face_roi[:, :, 2] = np.clip(face_roi[:, :, 2] * 1.2, 0, 255)
                        processed[y:y + h, x:x + w] = face_roi

                # Porcelain
                if self.filters_vars.get("Porcelain 🎀", ctk.BooleanVar()).get():
                    face_roi = processed[y:y + h, x:x + w].copy()
                    if face_roi.size > 0:
                        smoothed = cv2.bilateralFilter(face_roi, 15, 100, 100)
                        lightened = cv2.addWeighted(smoothed, 1.0, smoothed, 0, 20)
                        processed[y:y + h, x:x + w] = lightened

                # Glamour
                if self.filters_vars.get("Glamour ✨", ctk.BooleanVar()).get():
                    face_roi = processed[y:y + h, x:x + w].copy()
                    if face_roi.size > 0:
                        smoothed = cv2.bilateralFilter(face_roi, 9, 80, 80)
                        glamour = cv2.addWeighted(smoothed, 0.7, face_roi, 0.3, 5)
                        processed[y:y + h, x:x + w] = glamour

                # ✅✅ تطبيق الملصقات
                for sticker_name in self.sticker_names:
                    if sticker_name in self.filters_vars:
                        if self.filters_vars[sticker_name].get():
                            processed = self.overlay_sticker(processed, sticker_name, x, y, w, h)

            return processed

        except Exception as e:
            print(f"❌ خطأ في المعالجة: {e}")
            import traceback
            traceback.print_exc()
            return frame

    # =========================================================
    # ✅✅✅ دالة دمج الملصقات المحسّنة - بدون خلفية نهائياً
    # =========================================================
    def overlay_sticker(self, frame, img_name, x, y, w, h):
        """دمج الملصقات بشفافية 100% بدون أي خلفية"""
        try:
            if img_name not in self.sticker_images:
                return frame

            sticker = self.sticker_images[img_name].copy()

            if len(sticker.shape) < 3:
                return frame

            # ✅✅✅ إزالة الخلفية البيضاء/السوداء بذكاء
            if sticker.shape[2] == 3:
                # الصورة بدون قناة ألفا - نضيف واحدة
                print(f"🔄 معالجة {img_name} - إزالة الخلفية...")

                # تحويل لـ HSV للكشف الأفضل
                hsv = cv2.cvtColor(sticker, cv2.COLOR_BGR2HSV)

                # كشف الخلفية البيضاء (Saturation منخفض + Value عالي)
                lower_white = np.array([0, 0, 200])
                upper_white = np.array([180, 30, 255])
                white_mask = cv2.inRange(hsv, lower_white, upper_white)

                # كشف الخلفية السوداء
                lower_black = np.array([0, 0, 0])
                upper_black = np.array([180, 255, 50])
                black_mask = cv2.inRange(hsv, lower_black, upper_black)

                # دمج الماسكات
                bg_mask = cv2.bitwise_or(white_mask, black_mask)

                # قناة الألفا: 0 للخلفية، 255 للصورة
                alpha = cv2.bitwise_not(bg_mask)

                # دمج القنوات
                b, g, r = cv2.split(sticker)
                sticker = cv2.merge([b, g, r, alpha])
                print(f"✅ تمت إزالة الخلفية من {img_name}")

            elif sticker.shape[2] == 4:
                # الصورة لها قناة ألفا مسبقاً - نستخدمها مباشرة
                print(f"✅ {img_name} لديه شفافية جاهزة")

            # تحديد المواقع
            positions = {
                "Crown.png": (1.5, 0.7, 0.5, -1.0),
                "Graduation Cap.png": (1.6, 0.8, 0.5, -0.9),
                "Sunglasses.png": (1.0, 0.4, 0.0, 0.2),
                "Mustache.png": (0.6, 0.25, 0.2, 0.65),
                "Beard.png": (0.8, 0.6, 0.1, 0.5),
                "Cat Ears.png": (1.4, 0.7, 0.5, -0.85),
                "Rabbit Ears.png": (1.3, 0.8, 0.5, -0.9),
                "Mask.png": (0.9, 0.7, 0.05, 0.15),
                "Medical Mask.png": (0.8, 0.5, 0.1, 0.5),
                "Nose.png": (0.35, 0.3, 0.32, 0.4),
                "Necklace.png": (1.2, 0.5, -0.1, 0.8),
                "Hat.png": (1.4, 0.8, 0.5, -0.95),
                "Deer Antlers.png": (1.6, 1.0, 0.5, -0.85),
                "tog.png": (1.3, 1.3, 0.5, 0.5)
            }

            if img_name in positions:
                sw, sh, ox, oy = positions[img_name]
                nw, nh = int(w * sw), int(h * sh)

                if ox >= 0:
                    nx = x + int(w * ox)
                else:
                    nx = x + int(w * (0.5 + ox)) - int(nw * 0.5)

                if oy >= 0:
                    ny = y + int(h * oy)
                else:
                    ny = y + int(h * oy) + int(nh * oy)
            else:
                nw, nh = int(w * 1.0), int(h * 1.0)
                nx, ny = x, y

            if nw <= 0 or nh <= 0:
                return frame

            sticker_resized = cv2.resize(sticker, (nw, nh), interpolation=cv2.INTER_AREA)

            y1 = max(0, ny)
            y2 = min(frame.shape[0], ny + nh)
            x1 = max(0, nx)
            x2 = min(frame.shape[1], nx + nw)

            sy1 = max(0, y1 - ny)
            sy2 = sy1 + (y2 - y1)
            sx1 = max(0, x1 - nx)
            sx2 = sx1 + (x2 - x1)

            if y2 <= y1 or x2 <= x1:
                return frame

            roi = frame[y1:y2, x1:x2].copy()
            sticker_crop = sticker_resized[sy1:sy2, sx1:sx2]

            if roi.size == 0 or sticker_crop.size == 0:
                return frame

            # ✅✅✅ الدمج الصحيح 100%
            sticker_bgr = sticker_crop[:, :, :3]
            alpha_channel = sticker_crop[:, :, 3].astype(float) / 255.0

            # توسيع الألفا لـ3 قنوات
            alpha_mask = np.dstack([alpha_channel] * 3)

            # الدمج: foreground * alpha + background * (1 - alpha)
            blended = (sticker_bgr * alpha_mask + roi * (1 - alpha_mask)).astype(np.uint8)

            frame[y1:y2, x1:x2] = blended

            return frame

        except Exception as e:
            print(f"⚠️ خطأ في {img_name}: {e}")
            import traceback
            traceback.print_exc()
            return frame

    # =========================================================
    # وظائف التحكم
    # =========================================================
    def toggle_camera(self):
        """تشغيل/إيقاف الكاميرا"""
        if self.cap is None:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(1)

            if self.cap.isOpened():
                self.is_camera_mode = True
                self.btn_cam.configure(text="🛑 إيقاف الكاميرا", fg_color="#f44336")
                self.update_video_frame()
            else:
                messagebox.showerror("خطأ", "لم يتم العثور على كاميرا!")
                self.cap = None
        else:
            if self.cap.isOpened():
                self.cap.release()
            self.cap = None
            self.is_camera_mode = False
            self.btn_cam.configure(text="📷 تشغيل الكاميرا", fg_color="#4CAF50")
            self.video_display.configure(image=None, text="📷 اختر صورة أو شغل الكاميرا")

    def update_video_frame(self):
        """تحديث إطار الفيديو"""
        if self.cap is not None and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                processed_frame = self.process_frame(frame)
                self.current_processed_img = processed_frame

                img_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(img_rgb)

                try:
                    ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(850, 650))
                    self.video_display.configure(image=ctk_img, text="")
                except Exception as e:
                    print(f"⚠️ خطأ في العرض: {e}")

                self.after(20, self.update_video_frame)
            else:
                self.toggle_camera()

    def load_image_file(self):
        # ✅✅✅ تحميل صورة - مُصلح 100%
        print("📂 فتح نافذة اختيار الصورة...")
        file_path = filedialog.askopenfilename(
            title="اختر صورة",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"), ("All files", "*.*")]
        )

        if file_path:
            print(f"📁 المسار المختار: {file_path}")

            if self.cap is not None:
                print("📷 إغلاق الكاميرا...")
                self.toggle_camera()

            try:
                print("🔄 جاري قراءة الصورة...")
                self.original_static_img = cv2.imread(file_path)

                if self.original_static_img is not None:
                    self.is_camera_mode = False
                    print(f"✅ تم تحميل الصورة بنجاح! الأبعاد: {self.original_static_img.shape}")
                    print("🎨 جاري تطبيق الفلاتر...")
                    self.apply_filters_to_static()
                else:
                    print("❌ فشل في قراءة الصورة!")
                    messagebox.showerror("خطأ", "فشل في تحميل الصورة!")
            except Exception as e:
                print(f"❌ خطأ: {e}")
                import traceback
                traceback.print_exc()
                messagebox.showerror("خطأ", f"خطأ في تحميل الصورة: {e}")
        else:
            print("⚠️ لم يتم اختيار صورة")

    def apply_filters_to_static(self):
        """✅✅✅ تطبيق الفلاتر على الصورة الثابتة - مُصلح 100%"""
        if not hasattr(self, 'original_static_img') or self.original_static_img is None:
            print("⚠️ لا توجد صورة محملة")
            return

        try:
            print("🔄 بدء معالجة الصورة...")

            # نسخة جديدة من الصورة الأصلية
            img = self.original_static_img.copy()
            print(f"📐 أبعاد الصورة: {img.shape}")

            # تطبيق جميع الفلاتر
            processed = self.process_frame(img)
            self.current_processed_img = processed
            print("✅ تم تطبيق الفلاتر")

            # عرض النتيجة
            print("🖼️ جاري عرض النتيجة...")
            img_rgb = cv2.cvtColor(processed, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)
            ctk_img = ctk.CTkImage(img_pil, size=(850, 650))
            self.video_display.configure(image=ctk_img, text="")

            print("✅✅✅ تم عرض الصورة بنجاح!")

        except Exception as e:
            print(f"❌ خطأ في المعالجة: {e}")
            import traceback
            traceback.print_exc()

    def save_result(self):
        """حفظ الصورة"""
        if self.current_processed_img is not None:
            try:
                path = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("All files", "*.*")]
                )
                if path:
                    if cv2.imwrite(path, self.current_processed_img):
                        messagebox.showinfo("نجح", "✅ تم حفظ الصورة بنجاح!")
                    else:
                        messagebox.showerror("خطأ", "فشل الحفظ!")
            except Exception as e:
                messagebox.showerror("خطأ", f"خطأ: {e}")
        else:
            messagebox.showwarning("تنبيه", "⚠️ لا توجد صورة لحفظها!")

    def on_closing(self):
        """تنظيف الموارد"""
        if self.cap is not None and self.cap.isOpened():
            self.cap.release()
        self.destroy()


if __name__ == "__main__":
    app = RoyalMasterpieceFinal()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()