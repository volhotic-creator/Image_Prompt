from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ProductInfo:
    category: str = ""
    subtype: str = ""
    quantity: str = ""
    function: str = ""


@dataclass
class VisualStructure:
    shape: str = ""
    proportions: str = ""
    symmetry: str = ""
    dimensions_estimate: str = ""


@dataclass
class MaterialInfo:
    types: list[str] = field(default_factory=list)
    surface_characteristics: list[str] = field(default_factory=list)
    finish_types: list[str] = field(default_factory=list)


@dataclass
class ColorInfo:
    primary: list[str] = field(default_factory=list)
    secondary: list[str] = field(default_factory=list)
    accent: list[str] = field(default_factory=list)


@dataclass
class BrandingInfo:
    logos: list[str] = field(default_factory=list)
    brand_names: list[str] = field(default_factory=list)
    watermarks: list[str] = field(default_factory=list)
    labels: list[str] = field(default_factory=list)
    printed_text: list[str] = field(default_factory=list)
    engraved_text: list[str] = field(default_factory=list)
    stickers: list[str] = field(default_factory=list)
    serial_numbers: list[str] = field(default_factory=list)
    model_numbers: list[str] = field(default_factory=list)
    manufacturing_marks: list[str] = field(default_factory=list)

    def has_branding(self) -> bool:
        return any([
            self.logos, self.brand_names, self.watermarks, self.labels,
            self.printed_text, self.engraved_text, self.stickers,
            self.serial_numbers, self.model_numbers, self.manufacturing_marks,
        ])

    def summary(self) -> list[str]:
        items = []
        for attr, label in [
            ("logos", "Logo"), ("brand_names", "Brand name"),
            ("watermarks", "Watermark"), ("labels", "Label"),
            ("printed_text", "Printed text"), ("engraved_text", "Engraved text"),
            ("stickers", "Sticker"), ("serial_numbers", "Serial number"),
            ("model_numbers", "Model number"), ("manufacturing_marks", "Manufacturing mark"),
        ]:
            for val in getattr(self, attr):
                items.append(f"{label}: {val}")
        return items


@dataclass
class PhotographyInfo:
    camera_angle: str = ""
    camera_distance: str = ""
    perspective: str = ""
    lens_characteristics: str = ""
    lighting_setup: str = ""
    shadow_characteristics: str = ""


@dataclass
class BackgroundInfo:
    color: str = ""
    texture: str = ""
    gradients: str = ""
    reflections: str = ""


@dataclass
class ImageQuality:
    resolution_estimate: str = ""
    sharpness: str = ""
    noise_level: str = ""
    compression_artifacts: str = ""


@dataclass
class ImageContext:
    product: ProductInfo = field(default_factory=ProductInfo)
    visual_structure: VisualStructure = field(default_factory=VisualStructure)
    materials: MaterialInfo = field(default_factory=MaterialInfo)
    colors: ColorInfo = field(default_factory=ColorInfo)
    branding: BrandingInfo = field(default_factory=BrandingInfo)
    photography: PhotographyInfo = field(default_factory=PhotographyInfo)
    background: BackgroundInfo = field(default_factory=BackgroundInfo)
    quality: ImageQuality = field(default_factory=ImageQuality)

    def to_dict(self) -> dict:
        return {
            "product": self.product.__dict__,
            "visual_structure": self.visual_structure.__dict__,
            "materials": self.materials.__dict__,
            "colors": self.colors.__dict__,
            "branding": {
                **self.branding.__dict__,
                "has_branding": self.branding.has_branding(),
                "summary": self.branding.summary(),
            },
            "photography": self.photography.__dict__,
            "background": self.background.__dict__,
            "quality": self.quality.__dict__,
        }


@dataclass
class EditingInstruction:
    operation: str
    target: str
    method: str
    constraints: list[str] = field(default_factory=list)
    priority: int = 1


@dataclass
class EditingPlan:
    image_context: ImageContext
    instructions: list[EditingInstruction] = field(default_factory=list)
    quality_requirements: list[str] = field(default_factory=list)
    preservation_notes: list[str] = field(default_factory=list)

    def to_prompt(self) -> str:
        lines = ["# EDITING PLAN\n"]

        lines.append("## PRESERVATION REQUIREMENTS")
        for note in self.preservation_notes:
            lines.append(f"- {note}")

        lines.append("\n## EDITING INSTRUCTIONS")
        for i, instr in enumerate(self.instructions, 1):
            lines.append(f"\n### Step {i}: {instr.operation}")
            lines.append(f"Target: {instr.target}")
            lines.append(f"Method: {instr.method}")
            if instr.constraints:
                lines.append("Constraints:")
                for c in instr.constraints:
                    lines.append(f"  - {c}")

        lines.append("\n## QUALITY REQUIREMENTS")
        for req in self.quality_requirements:
            lines.append(f"- {req}")

        return "\n".join(lines)
