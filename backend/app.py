from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import requests
import numpy as np
import cv2
import io

app = Flask(__name__)
CORS(app)

TF_SERVING_URL = "http://tf-serving:8501/v1/models/style:predict"

def preprocess(file):
    """Read and preprocess image to 256x256 normalized tensor"""
    img = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(img, cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (256, 256))
    img = img.astype("float32") / 255.0
    return img

def blend_images(content_img, stylized_img, alpha=0.5):
    """
    Blend original content with stylized output
    alpha=0.0 -> fully stylized (current result)
    alpha=1.0 -> original content (no style)
    alpha=0.5 -> 50/50 blend (recommended starting point)
    """
    return (alpha * content_img + (1 - alpha) * stylized_img)

@app.route("/stylize", methods=["POST"])
def stylize():
    try:
        content_file = request.files["content"]
        style_file = request.files["style"]
        
        # Get style strength parameter (0.0 to 1.0, default 0.3)
        # Lower values = more style, higher values = more original content
        style_strength = float(request.form.get("strength", 0.3))
        style_strength = max(0.0, min(1.0, style_strength))  # Clamp to 0-1

        # Preprocess both images
        content = preprocess(content_file)
        style = preprocess(style_file)

        # Prepare payload
        payload = {
            "inputs": {
                "content_image": content[np.newaxis, ...].tolist(),
                "style_image": style[np.newaxis, ...].tolist()
            }
        }

        print(f"Sending request to TF Serving with strength={style_strength}...")
        response = requests.post(TF_SERVING_URL, json=payload, timeout=30)
        
        if response.status_code != 200:
            print(f"TF Serving error: {response.text}")
            return {"error": f"TF Serving returned {response.status_code}"}, 500
        
        result = response.json()

        # Extract output
        output = None
        if "outputs" in result:
            outputs = result["outputs"]
            if isinstance(outputs, dict) and "output" in outputs:
                output = outputs["output"]
            elif isinstance(outputs, list):
                output = outputs[0]
            else:
                output = outputs
        elif "predictions" in result:
            predictions = result["predictions"]
            output = predictions[0] if isinstance(predictions, list) else predictions
        else:
            raise ValueError("Unexpected TF Serving response format")

        if output is None:
            raise ValueError("Could not extract output from TF Serving")

        # Convert to numpy array
        stylized = np.array(output)
        if len(stylized.shape) == 4:
            stylized = stylized[0]

        # Blend original content with stylized output
        blended = blend_images(content, stylized, alpha=style_strength)
        
        # Convert to image
        final_img = np.clip(blended * 255, 0, 255).astype("uint8")
        final_img = cv2.cvtColor(final_img, cv2.COLOR_RGB2BGR)

        # Encode as JPEG
        _, buffer = cv2.imencode(".jpg", final_img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        return send_file(io.BytesIO(buffer), mimetype="image/jpeg")

    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")
        return {"error": "Style transfer timed out"}, 504
    except Exception as e:
        print("ERROR:", str(e))
        import traceback
        traceback.print_exc()
        return {"error": str(e)}, 500

@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)