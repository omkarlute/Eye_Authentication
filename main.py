# main.py

import cv2
from eye_authentication import detect_eyes, unlock_folder, lock_folder, enroll_face, authenticate_face

def main():
    print("Choose an option:")
    print("1. Enroll Face (Set Face Lock)")
    print("2. Authenticate Face (Unlock Folder)")

    choice = input("Enter your choice (1 or 2): ")

    if choice == '1':
        enroll_face()
    elif choice == '2':
        authenticate_face()
    else:
        print("Invalid choice. Please enter 1 or 2.")

if __name__ == "__main__":
    main()
