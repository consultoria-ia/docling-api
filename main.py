from fastapi import FastAPI, UploadFile, File
import tempfile, os

app = FastAPI()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    suffix = "." + file.filename.split(".")[-1].lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        if suffix == ".pdf":
            import pypdf
            reader = pypdf.PdfReader(tmp_path)
            pages = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    pages.append(f"## Página {i+1}\n\n{text}")
            markdown = "\n\n---\n\n".join(pages)

        elif suffix == ".pptx":
            from pptx import Presentation
            prs = Presentation(tmp_path)
            slides = []
            for i, slide in enumerate(prs.slides):
                texts = [shape.text for shape in slide.shapes if hasattr(shape, "text") and shape.text.strip()]
                if texts:
                    slides.append(f"## Slide {i+1}\n\n" + "\n\n".join(texts))
            markdown = "\n\n---\n\n".join(slides)

        elif suffix in [".docx", ".doc"]:
            import docx
            doc = docx.Document(tmp_path)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            markdown = "\n\n".join(paragraphs)

        else:
            return {"error": f"Formato {suffix} não suportado. Use PDF, PPTX ou DOCX."}

        return {"markdown": markdown, "filename": file.filename, "format": suffix}

    except Exception as e:
        return {"error": str(e), "filename": file.filename}

    finally:
        os.unlink(tmp_path)
