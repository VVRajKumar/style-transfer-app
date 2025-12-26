import tensorflow as tf
import tensorflow_hub as hub
import os

class StyleModel(tf.Module):
    def __init__(self):
        super().__init__()
        self.model = hub.load(
            "https://tfhub.dev/google/magenta/arbitrary-image-stylization-v1-256/2"
        )

    @tf.function(
        input_signature=[
            tf.TensorSpec(shape=[None, 256, 256, 3], dtype=tf.float32, name="content_image"),
            tf.TensorSpec(shape=[None, 256, 256, 3], dtype=tf.float32, name="style_image")
        ]
    )
    def serving_default(self, content_image, style_image):
        # Apply style from style_image to content_image
        stylized = self.model(content_image, style_image)[0]
        return {"output": stylized}

# Create model instance
style_model = StyleModel()

export_path = "models/style/1"
os.makedirs(export_path, exist_ok=True)

# Save with correct signature
tf.saved_model.save(
    style_model,
    export_path,
    signatures={"serving_default": style_model.serving_default}
)

print("✅ Model exported successfully to models/style/1")
print("✅ Model now accepts TWO inputs: content_image and style_image")