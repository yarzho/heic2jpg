from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, HTMLResponse
from PIL import Image
import pillow_heif
import io

app = FastAPI()

MAX_FREE_CONVERSIONS = 5
user_counter = {}

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h2>HEIC → JPG Converter</h2>
    <form action="/convert" method="post" enctype="multipart/form-data">
        Ваш email (для учёта конвертаций): <input type="email" name="email" required><br><br>
        Выберите HEIC файл: <input type="file" name="file" accept=".heic" required><br><br>
        <button type="submit">Конвертировать</button>
    </form>
    <p>Максимум 5 бесплатных конвертаций в день.</p>
    <p>Поддержать автора: <a href="https://www.paypal.com/donate?hosted_button_id=ВАШ_ID" target="_blank">PayPal</a></p>
    """

@app.post("/convert")
async def convert(file: UploadFile = File(...), email: str = Form(...)):
    count = user_counter.get(email, 0)
    if count >= MAX_FREE_CONVERSIONS:
        return HTMLResponse(f"<p>Вы исчерпали бесплатные конвертации. Поддержите автора через PayPal.</p>", status_code=403)

    if file.content_type != "image/heic":
        return {"error": "Файл не HEIC"}

    contents = await file.read()
    heif_file = pillow_heif.read_heif(contents)
    image = Image.frombytes(
        heif_file.mode,
        heif_file.size,
        heif_file.data
    )

    output = io.BytesIO()
    image.save(output, format="JPEG")
    output.seek(0)

    user_counter[email] = count + 1

    return FileResponse(output, media_type="image/jpeg", filename=file.filename.replace(".heic", ".jpg"))
