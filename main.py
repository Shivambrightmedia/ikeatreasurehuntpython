import cv2
from detector import IkeaDetector
from database import init_db, log_detection
import time

def main():
    init_db()
    detector = IkeaDetector('products')
    
    cap = cv2.VideoCapture(0)
    last_logged = {} # Avoid spamming DB

    print("Starting IKEA detection. Press 'q' to exit.")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        product = detector.detect(frame)
        
        if product:
            # Display text on frame
            cv2.putText(frame, f"Detected: {product}", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Log to DB if 5 seconds passed since last log for this product
            current_time = time.time()
            if product not in last_logged or current_time - last_logged[product] > 5:
                log_detection(product)
                last_logged[product] = current_time
                print(f"Logged detection: {product}")
        else:
            cv2.putText(frame, "No product detected", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow('IKEA Object Detection', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
