import cv2
camera=cv2.VideoCapture(0)

if camera.isOpened():
    print("Camera opened successfully")
    while True:
        success,frame=camera.read()
        if not success:
            print("Error")
            break
        cv2.imshow("Camera Preview",frame)
        key=cv2.waitKey(1)
        
        if key==ord('q'):
            break
        elif key==ord(" "):
            saved=cv2.imwrite("captured_photo.jpg",frame)
            if saved:
                print("Photo captured successfully")
                break
            print("Error couldn't save")
else:
    print("Unable to open camera")
camera.release()
cv2.destroyAllWindows()
