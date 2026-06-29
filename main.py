from fastapi import FastAPI, UploadFile, File, HTTPException
import tempfile, os, logging, traceback

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    tmp_path = None
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="Nome do arquivo não informado.")

        suffix = "." + file.filename.split(".")[-1].lower()
        logger.info(f"Recebendo arquivo: {file.filename} (suffix={suffix})")

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        logger.info(f"Arquivo salvo em {tmp_path} ({len(content)} bytes)")

        if suffix == ".pdf":
            import pypdf
            logger.info("Iniciando leitura com pypdf...")
            reader = pypdf.PdfReader(tmp_path)
            pages = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text() or ""
                if text.strip():
                    pages.append(f"## Página {i+1}\n\n{text.strip()}")
            markdown = "\n\n---\n\n".join(pages)
            logger.info(f"PDF processado: {len(reader.pages)} páginas, {len(markdown)} chars extraídos")

        elif suffix == ".pptx":
            from pptx import Presentation
            prs = Presentation(tmp_path)
            slides = []
            for i, slide in enumerate(prs.slides):
                texts = [
                    shape.text.strip()
                    for shape in slide.shapes
                    if hasattr(shape, "text") and shape.text.strip()
                ]
                if texts:
                    slides.append(f"## Slide {i+1}\n\n" + "\n\n".join(texts))
            markdown = "\n\n---\n\n".join(slides)

        elif suffix in [".docx", ".doc"]:
            import docx
            doc = docx.Document(tmp_path)
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            markdown = "\n\n".join(paragraphs)

        else:
            return {
                "error": f"Formato '{suffix}' não suportado. Use PDF, PPTX ou DOCX.",
                "filename": file.filename,
            }

        return {"markdown": markdown, "filename": file.filename, "format": suffix}

    except HTTPException:
        raise

    except Exception as e:
        tb = traceback.format_exc()
        logger.error(f"Erro ao processar {file.filename if file.filename else 'arquivo'}:\n{tb}")
        return {"error": str(e), "traceback": tb, "filename": file.filename}

    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception:
                pass
