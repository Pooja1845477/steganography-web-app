from flask import Flask, render_template, request, send_file
from PIL import Image
import io

app = Flask(__name__)

# ---------- ENCODE FUNCTION ----------
def encode_message(image, message):
    encoded = image.copy()
    width, height = image.size

    message += "#####"
    binary_message = ''.join(format(ord(char), '08b') for char in message)
    data_index = 0

    for y in range(height):
        for x in range(width):
            pixel = list(image.getpixel((x, y)))

            for i in range(3):
                if data_index < len(binary_message):
                    pixel[i] = pixel[i] & ~1 | int(binary_message[data_index])
                    data_index += 1

            encoded.putpixel((x, y), tuple(pixel))

            if data_index >= len(binary_message):
                return encoded

    return encoded


# ---------- DECODE FUNCTION ----------
def decode_message(image):
    binary_data = ""

    for pixel in image.getdata():
        for value in pixel[:3]:
            binary_data += str(value & 1)

    characters = [
        binary_data[i:i+8] for i in range(0, len(binary_data), 8)
    ]

    message = ""
    for char in characters:
        message += chr(int(char, 2))
        if message.endswith("#####"):
            break

    return message.replace("#####", "")


# ---------- ROUTES ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/encode", methods=["POST"])
def encode():
    image_file = request.files["image"]
    message = request.form["message"]

    image = Image.open(image_file)
    encoded_image = encode_message(image, message)

    buffer = io.BytesIO()
    encoded_image.save(buffer, format="PNG")
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="encoded_image.png",
        mimetype="image/png"
    )


@app.route("/decode", methods=["POST"])
def decode():
    image_file = request.files["image"]
    image = Image.open(image_file)
    message = decode_message(image)

    return render_template("result.html", message=message)


if __name__ == "__main__":
    app.run(debug=True)
