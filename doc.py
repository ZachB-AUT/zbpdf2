import pymupdf
from PIL import Image


class document:
    def __init__(self, path) -> None:
        self.path = path
        self.pdf = pymupdf.open(path)
        self.number_of_pages = self.pdf.page_count
        self.pages = [self.get_page_image(i) for i in range(self.number_of_pages)]

    def toc(self) -> list:
        return self.pdf.get_toc(simple=True)

    def number_of_embedded_files(self) -> int:
        return self.pdf.embfile_count()

    def attachments(self):
        names = self.pdf.embfile_names()
        return [self.pdf.embfile_info(name) for name in names]

    def get_page_image(self, page_number):
        page_pixmap = self.pdf.get_page_pixmap(page_number)
        image = page_pixmap.pil_image()
        return image

    def ascii_toc(self):
        outputString = ""
        outputString += "-----------------------------\n"
        outputString += "------Table of Contents------\n"
        outputString += "-----------------------------\n"
        for item in self.toc():
            substring = "|"
            for _ in range(item[0]):
                substring += "-"
            substring += f"{item[1]}"
            outputString += f"{substring}\n"

        return outputString
