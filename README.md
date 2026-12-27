# PDF Compressor (500 KB target)

Compress a PDF by rasterizing its pages and progressively lowering resolution and JPEG quality. The default target is 500 KB. The program only publishes an output PDF after verifying that its size is less than or equal to the requested target; if no attempt meets the limit, it reports failure and does not leave an oversized output.

## Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Launch the UI

```powershell
streamlit run app.py
```

Upload a PDF, set a maximum size in KB (the UI caps the target below the uploaded file's current size), and select **Compress PDF**. When compression completes, click **Download compressed PDF** to receive the file named `<input-name>_compressed_<target-size>kb.pdf`. The app uses temporary storage and does not save the result to Downloads in the background; your browser handles the file after you click download.

## Run from the command line

```powershell
python compress_pdf.py "C:\path\to\input.pdf" --target-kb 500
```

By default, the output is written to your Downloads folder as `<input-name>_compressed_<target-size>kb.pdf`. Supply `--output "C:\path\to\result.pdf"` to choose a different folder and base name; the target suffix is still appended, producing `result_compressed_500kb.pdf` for a 500 KB target.

## Important limitation

This method converts every page into a JPEG image. The resulting pages are not text-searchable or selectable, and interactive elements such as form fields and links are not preserved. Keep the original PDF.
