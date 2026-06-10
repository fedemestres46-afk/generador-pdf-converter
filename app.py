from __future__ import annotations

import base64
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel


app = FastAPI(title="Generador PDF Converter")


class ConvertRequest(BaseModel):
    filename: str
    file_base64: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/convert")
def convert_docx_to_pdf(request: ConvertRequest) -> Response:
    if not request.filename.lower().endswith(".docx"):
        raise HTTPException(status_code=400, detail="Solo se aceptan archivos .docx")

    libreoffice = shutil.which("libreoffice") or shutil.which("soffice")
    if not libreoffice:
        raise HTTPException(status_code=500, detail="LibreOffice no esta instalado")

    try:
        docx_bytes = base64.b64decode(request.file_base64)
    except Exception as error:  # noqa: BLE001
        raise HTTPException(status_code=400, detail="Archivo base64 invalido") from error

    safe_name = Path(request.filename).name
    with tempfile.TemporaryDirectory() as tmp_dir_name:
        tmp_dir = Path(tmp_dir_name)
        input_path = tmp_dir / safe_name
        output_dir = tmp_dir / "out"
        output_dir.mkdir()
        input_path.write_bytes(docx_bytes)

        command = [
            libreoffice,
            "--headless",
            "--nologo",
            "--nofirststartwizard",
            "--convert-to",
            "pdf",
            "--outdir",
            str(output_dir),
            str(input_path),
        ]

        env = os.environ.copy()
        env["HOME"] = tmp_dir_name
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=90,
            env=env,
            check=False,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "LibreOffice no pudo convertir el archivo").strip()
            raise HTTPException(status_code=500, detail=detail)

        pdf_path = output_dir / f"{input_path.stem}.pdf"
        if not pdf_path.exists():
            raise HTTPException(status_code=500, detail="LibreOffice no genero el PDF")

        pdf_bytes = pdf_path.read_bytes()
        pdf_filename = pdf_path.name

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{pdf_filename}"'},
    )
