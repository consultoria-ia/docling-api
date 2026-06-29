from fastapi import FastAPI, UploadFile, File
from docling.document_converter import DocumentConverter
import tempfile, os

app = FastAPI()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    suffix = "." + file.filename.split(".")[-1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        result = DocumentConverter().convert(tmp_path)
        markdown = result.document.export_to_markdown()
        return {"markdown": markdown, "filename": file.filename}
    finally:
        os.unlink(tmp_path)
