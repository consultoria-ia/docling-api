from fastapi import FastAPI, UploadFile, File
from markitdown import MarkItDown
import tempfile, os

app = FastAPI()
md = MarkItDown()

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
        result = md.convert(tmp_path)
        return {"markdown": result.text_content, "filename": file.filename}
    finally:
        os.unlink(tmp_path)
