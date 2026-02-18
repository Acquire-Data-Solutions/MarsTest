import cv2
import numpy as np
import easyocr
from types import SimpleNamespace

ALPHANUMERIC_CHARS = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'

class OCRWrapper:
    _instance = None  

    def __init__(self):
        self.reader = None
        self.args = None
        self.sharpen_kernel = None
        self.thresh = False

    @classmethod
    def configOCR(cls,
                  use_gpu=False,
                  n_width=250,
                  n_height=250,
                  decoder="greedy",
                  detail=0,
                  paragraph=False,
                  canvas_size=250,
                  workers=0,
                  chars=ALPHANUMERIC_CHARS,
                  sharpen_kernel="0,-1,0;-1,5,-1;0,-1,0",
                  thresh=75):
        """
        initialize OCR environment.
        Call this once from LabVIEW .
        """
        if cls._instance is None:
            cls._instance = OCRWrapper()
        inst = cls._instance

        if inst.reader is None:
            inst.reader = easyocr.Reader(['en'], gpu=use_gpu, cudnn_benchmark=use_gpu)

        inst.args = SimpleNamespace(
            n_width=n_width,
            n_height=n_height,
            decoder=decoder,
            detail=detail,
            paragraph=paragraph,
            canvas_size=canvas_size,
            workers=workers,
            chars=chars,
            batch=1,
            show_time=False,
            cpu=not use_gpu
        )

        # parse sharpen kernel string
        try:
            if isinstance(sharpen_kernel, str) and sharpen_kernel.strip().lower() != "false":
                inst.sharpen_kernel = np.array(
                    [[int(x) for x in row.split(",")] for row in sharpen_kernel.split(";")],
                    dtype=np.int32
                )
            else:
                inst.sharpen_kernel = None
        except Exception:
            inst.sharpen_kernel = None

        inst.thresh = int(thresh) if isinstance(thresh, (int, float)) and 0 <= thresh <= 255 else False
        return True

    @classmethod
    def shutdown(cls):
        """Release reader and resources."""
        if cls._instance is not None:
            # easyocr.Reader has no explicit close; delete to free GPU memory
            cls._instance.reader = None
            cls._instance.args = None
            cls._instance.sharpen_kernel = None
            cls._instance.thresh = False
            cls._instance = None
        return True

    # --- helper methods ---
    @staticmethod
    def _sharpen_edges(frame, kernel):
        return cv2.filter2D(frame, -1, kernel)

    @staticmethod
    def _convert2binary(frame, thresh):
        _, binary_frame = cv2.threshold(frame, thresh, 255, cv2.THRESH_BINARY)
        return binary_frame

    @staticmethod
    def _rotate_frame(frame, angle):
        (h, w) = frame.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        cos = np.abs(M[0, 0])
        sin = np.abs(M[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        M[0, 2] += (new_w / 2) - center[0]
        M[1, 2] += (new_h / 2) - center[1]
        return cv2.warpAffine(frame, M, (new_w, new_h), borderValue=(0, 0, 0))

    def _preprocess_frame(self, frame, img_path):
        # assume LabVIEW marshals to numpy ndarray;
        if frame.ndim == 3 and frame.shape[2] == 3:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # else assume already grayscale (2D)

        if self.sharpen_kernel is not None:
            frame = self._sharpen_edges(frame, self.sharpen_kernel)

        if self.thresh is not False:
            frame = self._convert2binary(frame, self.thresh)

        angle = 0  # -45
        if 'right' in (img_path or ""):
            angle += -90

        frame = self._rotate_frame(frame, angle)
        return frame

    def _read_text_batched(self, imgs):
        result = self.reader.readtext_batched(
            imgs,
            n_width=self.args.n_width,
            n_height=self.args.n_height,
            decoder=self.args.decoder,
            detail=self.args.detail,
            paragraph=self.args.paragraph,
            canvas_size=self.args.canvas_size,
            workers=self.args.workers,
            allowlist=self.args.chars
        )
        return ["".join(r) for r in result]

    @classmethod
    def ocr_image(cls, img, img_path=""):
        """
        Process a single image and return OCR string.
        Requires configOCR to have been called once.
        """
        if cls._instance is None or cls._instance.reader is None:
            raise RuntimeError("OCR not configured. Call OCRWrapper.configOCR(...) first.")

        inst = cls._instance
        
        if not hasattr(img, "shape"): 
            img = np.asarray(img, dtype=np.uint8)
        
        if (img is None or
            not isinstance(img, np.ndarray) or
            img.size == 0 or
            img.ndim not in (2, 3) or
            (img.ndim == 3 and img.shape[2] != 3) or
            img.shape[0] == 0 or
            img.shape[1] == 0):
            return "EMPTY_OCR"
            
        pre = inst._preprocess_frame(img, img_path)
        results = inst._read_text_batched([pre])
        text = results[0].strip() if results and len(results) > 0 else "EMPTY_OCR"
        
        if len(text) <2:
            for trial_angle in [-135]:
                retry_frame = inst._rotate_frame(pre, trial_angle)
                retry_results = inst._read_text_batched([retry_frame])
                retry_text = retry_results[0].strip() if retry_results and len(retry_results) > 0 else ""
                if len(retry_text)>= 3:
                    text = retry_text
                    break
                if len(retry_text) > len(text):
                    text = retry_text
                    
        return text



def configOCR(*args, **kwargs):
    """
    LabVIEW calls this as the module-level function.
    It forwards to OCRWrapper.configOCR and returns its result.
    """
    return OCRWrapper.configOCR(*args, **kwargs)


def ocr_image(img, img_path=""):
    """
    LabVIEW calls this to OCR a single image.
    img should be a NumPy ndarray (H,W) or (H,W,3).
    """
    return OCRWrapper.ocr_image(img, img_path)


def shutdown():
    """Forwarding shutdown function for LabVIEW to free resources."""
    return OCRWrapper.shutdown()
