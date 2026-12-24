"""Interactive menu of small Python learning utilities."""

from __future__ import annotations

from difflib import SequenceMatcher
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


def _output_path(prompt: str, default_name: str) -> Path:
    requested = input(f"{prompt} [{default_name}]: ").strip()
    output = Path(requested or default_name).expanduser()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {output}")
    return output


def proofreading() -> None:
    import lmproof

    text = input("Enter the text to proofread: ")
    proofreader = lmproof.load("en")
    print("Correction:", proofreader.proofread(text))


def pdf_to_csv() -> None:
    import tabula

    filename = Path(input("Enter PDF file path: ").strip()).expanduser()
    if not filename.is_file():
        raise FileNotFoundError(filename)

    tables = tabula.read_pdf(str(filename), pages="all")
    if not tables:
        print("No tables were found.")
        return

    for index, table in enumerate(tables, start=1):
        output = filename.with_name(f"{filename.stem}_{index}.csv")
        if output.exists():
            raise FileExistsError(f"Refusing to overwrite existing file: {output}")
        table.to_csv(output, index=False)
        print(f"Saved {output}")


def images_to_pdf() -> None:
    import img2pdf
    from tkinter import Tk, filedialog

    root = Tk()
    root.withdraw()
    filenames = filedialog.askopenfilenames(
        title="Choose images",
        filetypes=[("Images", "*.jpg *.jpeg *.png *.tif *.tiff *.bmp")],
    )
    root.destroy()
    if not filenames:
        print("No images selected.")
        return

    output = _output_path("Output PDF", "images-converted.pdf")
    with output.open("xb") as file:
        file.write(img2pdf.convert([str(filename) for filename in filenames]))
    print(f"Saved {output.resolve()}")


def download_youtube_video() -> None:
    from pytube import YouTube

    link = input("Enter a video URL you are authorized to download: ").strip()
    video = YouTube(link)
    stream = video.streams.filter(progressive=True, file_extension="mp4").order_by(
        "resolution"
    ).desc().first()
    if stream is None:
        raise RuntimeError("No progressive MP4 stream is available for this video.")
    destination = stream.download()
    print(f"Downloaded to {destination}")


def text_to_speech() -> None:
    from gtts import gTTS
    from pygame import mixer

    text = input("Enter text to speak: ").strip()
    if not text:
        print("No text entered.")
        return

    output = _output_path("Output audio file", "output.mp3")
    gTTS(text=text, lang="en").save(str(output))
    mixer.init()
    mixer.music.load(str(output))
    mixer.music.play()


def create_pdf_with_images() -> None:
    from fpdf import FPDF
    from tkinter import Tk, filedialog

    root = Tk()
    root.withdraw()
    filenames = filedialog.askopenfilenames(
        title="Choose images",
        filetypes=[("Images", "*.jpg *.jpeg *.png")],
    )
    root.destroy()
    if not filenames:
        print("No images selected.")
        return

    pdf = FPDF()
    for filename in filenames:
        pdf.add_page()
        pdf.image(filename, x=10, y=10, w=190)
    output = _output_path("Output PDF", "image-pages.pdf")
    pdf.output(str(output))
    print(f"Saved {output.resolve()}")


def plagiarism_checker() -> None:
    first = Path(input("Enter first text file path: ").strip()).expanduser()
    second = Path(input("Enter second text file path: ").strip()).expanduser()
    first_text = first.read_text(encoding="utf-8", errors="replace")
    second_text = second.read_text(encoding="utf-8", errors="replace")
    similarity = SequenceMatcher(None, first_text, second_text).ratio()
    print(f"Text similarity: {similarity:.1%}")
    print("This heuristic is not a plagiarism determination.")


def url_shortening() -> None:
    url = input("Enter a URL to send to TinyURL: ").strip()
    if not url.startswith(("https://", "http://")):
        raise ValueError("Enter a complete http:// or https:// URL.")

    endpoint = "https://tinyurl.com/api-create.php?" + urlencode({"url": url})
    with urlopen(endpoint, timeout=10) as response:
        short_url = response.read().decode("utf-8").strip()
    print(short_url)


def main() -> None:
    actions = {
        "1": proofreading,
        "2": pdf_to_csv,
        "3": images_to_pdf,
        "4": download_youtube_video,
        "5": text_to_speech,
        "6": create_pdf_with_images,
        "7": plagiarism_checker,
        "8": url_shortening,
    }
    while True:
        print(
            "\nChoose an option:\n"
            "1. Proofreading\n"
            "2. PDF tables to CSV\n"
            "3. Images to PDF\n"
            "4. Download a video you are authorized to save\n"
            "5. Text to speech\n"
            "6. Create a PDF from images\n"
            "7. Compare two text files\n"
            "8. Shorten a URL with TinyURL\n"
            "9. Exit"
        )
        choice = input("Enter the number of your choice: ").strip()
        if choice == "9":
            print("Exiting.")
            return
        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Enter a number from 1 to 9.")
            continue
        action()


if __name__ == "__main__":
    main()
