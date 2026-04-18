import cv2
import os
from database import log_detection

class IkeaDetector:
    def __init__(self, reference_dir='products'):
        self.sift = cv2.SIFT_create()
        self.bf = cv2.BFMatcher()
        self.references = []
        self.load_references(reference_dir)

    def load_references(self, directory):
        if not os.path.exists(directory):
            os.makedirs(directory)
            return
        
        for filename in os.listdir(directory):
            if filename.endswith(('.jpg', '.png', '.jpeg')):
                img_path = os.path.join(directory, filename)
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    kp, des = self.sift.detectAndCompute(img, None)
                    self.references.append({
                        'name': os.path.splitext(filename)[0],
                        'kp': kp,
                        'des': des,
                        'img': img
                    })
        print(f"Loaded {len(self.references)} reference products.")

    def detect(self, frame):
        name, count = self.detect_with_count(frame)
        if count > 30:
            return name
        return None

    def detect_with_count(self, frame):
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        kp_frame, des_frame = self.sift.detectAndCompute(gray_frame, None)
        
        if des_frame is None:
            return None, 0

        best_match_name = None
        max_matches = 0

        for ref in self.references:
            matches = self.bf.knnMatch(ref['des'], des_frame, k=2)
            
            good_matches = []
            for match in matches:
                if len(match) == 2:
                    m, n = match
                    if m.distance < 0.6 * n.distance:
                        good_matches.append(m)

            if len(good_matches) > max_matches:
                max_matches = len(good_matches)
                best_match_name = ref['name']
        
        return best_match_name, max_matches
