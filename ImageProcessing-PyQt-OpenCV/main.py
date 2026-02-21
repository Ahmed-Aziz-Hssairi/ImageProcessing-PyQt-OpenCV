from PyQt5 import QtWidgets, uic, QtGui
from PyQt5.QtWidgets import QFileDialog
from PyQt5.QtGui import QPixmap
import cv2
import sys
import numpy as np
import matplotlib.pyplot as plt

qtcreator_file = "design.ui"
Ui_MainWindow, QtBaseClass = uic.loadUiType(qtcreator_file)

class DesignWindow(QtWidgets.QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(DesignWindow, self).__init__()
        self.setupUi(self)

        self.img = None
        self.img_gray = None

        self.Browse.clicked.connect(self.get_image)
        self.DisplayRedChan.clicked.connect(self.showRedChannel)
        self.DisplayGreenChan.clicked.connect(self.showGreenChannel)
        self.DisplayBlueChan.clicked.connect(self.showBlueChannel)
        self.DisplayColorHist.clicked.connect(self.show_HistColor)
        self.DisplayGrayImg.clicked.connect(self.show_UpdatedImgGray)
        self.DisplayGrayHist.clicked.connect(self.show_HistGray)

    def convert_cv_qt(self, cv_image):
        h, w, ch = cv_image.shape
        bytes_per_line = ch * w
        qt_img = QtGui.QImage(
            cv_image.data, w, h, bytes_per_line, QtGui.QImage.Format_BGR888
        )
        return QPixmap.fromImage(qt_img)

    def showDimensions(self):
        h, w, ch = self.img.shape
        self.Dimensions.setText(f"Hauteur: {h}\nLargeur: {w}\nCanaux: {ch}")

    def get_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choisir une image", "", "Images (*.png *.jpg *.jpeg)"
        )

        if file_path:
            self.img = cv2.imread(file_path)
            pixmap = self.convert_cv_qt(self.img)
            self.OriginalImg.setPixmap(pixmap)
            self.OriginalImg.setScaledContents(True)
            self.showDimensions()

    def showRedChannel(self):
        if self.img is not None:
            red = self.img[:, :, 2]
            red_img = cv2.merge([np.zeros_like(red), np.zeros_like(red), red])
            self.RedChannel.setPixmap(self.convert_cv_qt(red_img))
            self.RedChannel.setScaledContents(True)

    def showGreenChannel(self):
        if self.img is not None:
            green = self.img[:, :, 1]
            green_img = cv2.merge([np.zeros_like(green), green, np.zeros_like(green)])
            self.GreenChannel.setPixmap(self.convert_cv_qt(green_img))
            self.GreenChannel.setScaledContents(True)

    def showBlueChannel(self):
        if self.img is not None:
            blue = self.img[:, :, 0]
            blue_img = cv2.merge([blue, np.zeros_like(blue), np.zeros_like(blue)])
            self.BlueChannel.setPixmap(self.convert_cv_qt(blue_img))
            self.BlueChannel.setScaledContents(True)

    def show_HistColor(self):
        if self.img is not None:
            colors = ('b', 'g', 'r')
            plt.figure()
            for i, col in enumerate(colors):
                hist = cv2.calcHist([self.img], [i], None, [256], [0, 256])
                plt.plot(hist, color=col)
            plt.title("Histogramme Couleur")
            plt.savefig("Color_Histogram.png")
            plt.close()

            self.ColorHist.setPixmap(QPixmap("Color_Histogram.png"))
            self.ColorHist.setScaledContents(True)

    def getContrast(self):
        try:
            return float(self.Contrast.text())
        except:
            return 1.0

    def getBrightness(self):
        try:
            return int(self.Brightness.text())
        except:
            return 0

    def show_UpdatedImgGray(self):
        if self.img is not None:
            alpha = self.getContrast()
            beta = self.getBrightness()

            gray = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY)
            self.img_gray = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)

            gray_bgr = cv2.cvtColor(self.img_gray, cv2.COLOR_GRAY2BGR)
            self.GrayImg.setPixmap(self.convert_cv_qt(gray_bgr))
            self.GrayImg.setScaledContents(True)

    def calc_HistGray(self):
        hist = cv2.calcHist([self.img_gray], [0], None, [256], [0, 256])
        return hist

    def show_HistGray(self):
        if self.img_gray is not None:
            hist = self.calc_HistGray()
            plt.figure()
            plt.plot(hist, color='black')
            plt.title("Histogramme Niveaux de Gris")
            plt.savefig("Gray_Histogram.png")
            plt.close()

            self.GrayHist.setPixmap(QPixmap("Gray_Histogram.png"))
            self.GrayHist.setScaledContents(True)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DesignWindow()
    window.show()
    sys.exit(app.exec_())