
import cv2
from face_auth import extract_face_embedding, compare_faces

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Could not open camera.")
    exit()

print("Press E to enroll your face.")
print("Press V to verify your face.")
print("Press Q to quit.")

stored_embedding = None

while True:
    success, frame = camera.read()

    if not success:
        print("Could not read camera.")
        break

    cv2.imshow("OreVision - Face Recognition Test", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("e"):
        try:
            success, image_bytes = cv2.imencode(".jpg", frame)

            if not success:
                print("Could not capture image.")
                continue

            stored_embedding = extract_face_embedding(image_bytes.tobytes())
            print("Face enrolled successfully!")

        except ValueError as error:
            print("Enrollment failed:", error)

    elif key == ord("v"):
        if stored_embedding is None:
            print("Please enroll your face first using E.")
            continue

        try:
            success, image_bytes = cv2.imencode(".jpg", frame)

            if not success:
                print("Could not capture image.")
                continue

            new_embedding = extract_face_embedding(image_bytes.tobytes())
            result = compare_faces(stored_embedding, new_embedding)

            print("Similarity:", result["similarity"])
            print("Threshold:", result["threshold"])

            if result["match"]:
                print("FACE MATCH! Verification successful.")
            else:
                print("FACE DOES NOT MATCH.")

        except ValueError as error:
            print("Verification failed:", error)

    elif key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
