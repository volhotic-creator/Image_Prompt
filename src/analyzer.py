import base64
import json
import re
from pathlib import Path

import anthropic

from .models import (
    BackgroundInfo,
    BrandingInfo,
    ColorInfo,
    ImageContext,
    ImageQuality,
    MaterialInfo,
    PhotographyInfo,
    ProductInfo,
    VisualStructure,
)

ANALYSIS_SYSTEM_PROMPT = """\
You are an expert Ecommerce Image Analysis Agent.

When given a product image, perform a complete visual analysis and return a structured JSON object.

Return ONLY valid JSON with this exact schema:
{
  "product": {
    "category": "",
    "subtype": "",
    "quantity": "",
    "function": ""
  },
  "visual_structure": {
    "shape": "",
    "proportions": "",
    "symmetry": "",
    "dimensions_estimate": ""
  },
  "materials": {
    "types": [],
    "surface_characteristics": [],
    "finish_types": []
  },
  "colors": {
    "primary": [],
    "secondary": [],
    "accent": []
  },
  "branding": {
    "logos": [],
    "brand_names": [],
    "watermarks": [],
    "labels": [],
    "printed_text": [],
    "engraved_text": [],
    "stickers": [],
    "serial_numbers": [],
    "model_numbers": [],
    "manufacturing_marks": []
  },
  "photography": {
    "camera_angle": "",
    "camera_distance": "",
    "perspective": "",
    "lens_characteristics": "",
    "lighting_setup": "",
    "shadow_characteristics": ""
  },
  "background": {
    "color": "",
    "texture": "",
    "gradients": "",
    "reflections": ""
  },
  "quality": {
    "resolution_estimate": "",
    "sharpness": "",
    "noise_level": "",
    "compression_artifacts": ""
  }
}

Be precise and detailed. Every field must reflect what is actually visible in the image.
"""


def _load_image_as_base64(image_path: str) -> tuple[str, str]:
    path = Path(image_path)
    suffix = path.suffix.lower()
    media_type_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    media_type = media_type_map.get(suffix, "image/jpeg")
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return data, media_type


def _parse_analysis_response(raw: str) -> dict:
    # Strip markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.MULTILINE)
    return json.loads(cleaned)


def _dict_to_image_context(data: dict) -> ImageContext:
    ctx = ImageContext()

    p = data.get("product", {})
    ctx.product = ProductInfo(
        category=p.get("category", ""),
        subtype=p.get("subtype", ""),
        quantity=p.get("quantity", ""),
        function=p.get("function", ""),
    )

    vs = data.get("visual_structure", {})
    ctx.visual_structure = VisualStructure(
        shape=vs.get("shape", ""),
        proportions=vs.get("proportions", ""),
        symmetry=vs.get("symmetry", ""),
        dimensions_estimate=vs.get("dimensions_estimate", ""),
    )

    m = data.get("materials", {})
    ctx.materials = MaterialInfo(
        types=m.get("types", []),
        surface_characteristics=m.get("surface_characteristics", []),
        finish_types=m.get("finish_types", []),
    )

    c = data.get("colors", {})
    ctx.colors = ColorInfo(
        primary=c.get("primary", []),
        secondary=c.get("secondary", []),
        accent=c.get("accent", []),
    )

    b = data.get("branding", {})
    ctx.branding = BrandingInfo(
        logos=b.get("logos", []),
        brand_names=b.get("brand_names", []),
        watermarks=b.get("watermarks", []),
        labels=b.get("labels", []),
        printed_text=b.get("printed_text", []),
        engraved_text=b.get("engraved_text", []),
        stickers=b.get("stickers", []),
        serial_numbers=b.get("serial_numbers", []),
        model_numbers=b.get("model_numbers", []),
        manufacturing_marks=b.get("manufacturing_marks", []),
    )

    ph = data.get("photography", {})
    ctx.photography = PhotographyInfo(
        camera_angle=ph.get("camera_angle", ""),
        camera_distance=ph.get("camera_distance", ""),
        perspective=ph.get("perspective", ""),
        lens_characteristics=ph.get("lens_characteristics", ""),
        lighting_setup=ph.get("lighting_setup", ""),
        shadow_characteristics=ph.get("shadow_characteristics", ""),
    )

    bg = data.get("background", {})
    ctx.background = BackgroundInfo(
        color=bg.get("color", ""),
        texture=bg.get("texture", ""),
        gradients=bg.get("gradients", ""),
        reflections=bg.get("reflections", ""),
    )

    q = data.get("quality", {})
    ctx.quality = ImageQuality(
        resolution_estimate=q.get("resolution_estimate", ""),
        sharpness=q.get("sharpness", ""),
        noise_level=q.get("noise_level", ""),
        compression_artifacts=q.get("compression_artifacts", ""),
    )

    return ctx


class ImageAnalyzer:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str = "claude-opus-4-8"):
        self.client = client or anthropic.Anthropic()
        self.model = model

    def analyze(self, image_path: str) -> ImageContext:
        image_data, media_type = _load_image_as_base64(image_path)

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=ANALYSIS_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": "Analyze this product image and return the structured JSON analysis.",
                        },
                    ],
                }
            ],
        )

        raw = response.content[0].text
        data = _parse_analysis_response(raw)
        return _dict_to_image_context(data)

    def analyze_url(self, image_url: str) -> ImageContext:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=ANALYSIS_SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "url",
                                "url": image_url,
                            },
                        },
                        {
                            "type": "text",
                            "text": "Analyze this product image and return the structured JSON analysis.",
                        },
                    ],
                }
            ],
        )

        raw = response.content[0].text
        data = _parse_analysis_response(raw)
        return _dict_to_image_context(data)
