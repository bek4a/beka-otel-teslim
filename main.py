
















import os
import sys






PROJE_KLASORU = os.path.dirname(os.path.abspath(__file__))
if PROJE_KLASORU not in sys.path:
    sys.path.insert(0, PROJE_KLASORU)

from arayuz.uygulama import Uygulama


def main():





    uygulama = Uygulama()
    uygulama.mainloop()





if __name__ == "__main__":
    main()
