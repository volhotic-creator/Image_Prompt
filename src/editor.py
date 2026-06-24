import anthropic

from .models import EditingInstruction, EditingPlan, ImageContext

PRESERVATION_ATTRIBUTES = [
    "product geometry",
    "product proportions",
    "product dimensions",
    "product perspective",
    "product orientation",
    "product materials",
    "product textures",
    "product surface finish",
    "product colors",
    "product reflections",
    "product shadows",
    "product lighting",
    "product focus",
    "product sharpness",
    "product manufacturing details",
    "product mechanical features",
    "product edges",
    "product holes",
    "product grooves",
    "product mounting points",
]

QUALITY_REQUIREMENTS = [
    "Marketplace-ready quality",
    "Professional studio appearance",
    "Photorealistic reconstruction",
    "No distortion or deformation",
    "No missing details",
    "No altered dimensions or proportions",
    "No visible editing traces",
    "No AI-generated appearance artifacts",
]

BRANDING_ELEMENTS = [
    "logos",
    "brand names",
    "trademarks",
    "watermarks",
    "printed text",
    "engraved text",
    "labels",
    "stickers",
    "serial numbers",
    "model numbers",
    "manufacturing marks",
]


def _build_preservation_notes(ctx: ImageContext) -> list[str]:
    notes = []
    notes.append(
        f"Preserve the {ctx.product.category} ({ctx.product.subtype}) exactly as photographed"
    )
    if ctx.materials.types:
        notes.append(f"Preserve material appearance: {', '.join(ctx.materials.types)}")
    if ctx.materials.finish_types:
        notes.append(f"Preserve surface finish: {', '.join(ctx.materials.finish_types)}")
    if ctx.colors.primary:
        notes.append(f"Preserve primary colors: {', '.join(ctx.colors.primary)}")
    notes.append(
        f"Preserve lighting setup: {ctx.photography.lighting_setup}"
    )
    notes.append(
        f"Preserve shadow characteristics: {ctx.photography.shadow_characteristics}"
    )
    notes.append(
        f"Preserve camera perspective: {ctx.photography.perspective} "
        f"at {ctx.photography.camera_angle}"
    )
    return notes


class EditingPlanner:
    def __init__(self, client: anthropic.Anthropic | None = None, model: str = "claude-opus-4-8"):
        self.client = client or anthropic.Anthropic()
        self.model = model

    def plan_branding_removal(self, ctx: ImageContext) -> EditingPlan:
        preservation_notes = _build_preservation_notes(ctx)
        branding_summary = ctx.branding.summary()

        if not branding_summary:
            return EditingPlan(
                image_context=ctx,
                instructions=[],
                quality_requirements=QUALITY_REQUIREMENTS,
                preservation_notes=preservation_notes,
            )

        instructions = []
        for item in branding_summary:
            instructions.append(
                EditingInstruction(
                    operation="REMOVE_BRANDING",
                    target=item,
                    method=(
                        "Content-aware reconstruction using surrounding texture, "
                        "material, color, and lighting as reference. "
                        "Inpaint the area seamlessly to match the product surface."
                    ),
                    constraints=[
                        "Do not alter surrounding product geometry",
                        "Match exact texture, color, and sheen of adjacent surface",
                        "Maintain consistent lighting and shadow falloff",
                        "Reconstruct any underlying surface detail (grooves, edges, curves)",
                        "Result must appear as original unbranded product",
                    ],
                    priority=1,
                )
            )

        return EditingPlan(
            image_context=ctx,
            instructions=instructions,
            quality_requirements=QUALITY_REQUIREMENTS,
            preservation_notes=preservation_notes,
        )

    def plan_background_replacement(
        self, ctx: ImageContext, target_background: str
    ) -> EditingPlan:
        preservation_notes = _build_preservation_notes(ctx)

        instructions = [
            EditingInstruction(
                operation="ISOLATE_PRODUCT",
                target="Product silhouette",
                method=(
                    "Precise edge masking along every product boundary. "
                    "Preserve sub-pixel edge detail, transparency, and fine detail "
                    "such as thin wires, mesh, or perforations."
                ),
                constraints=[
                    "No edge fringing or halo artifacts",
                    "Preserve all fine product details at boundary",
                    "Include product shadow in isolation mask if applicable",
                ],
                priority=1,
            ),
            EditingInstruction(
                operation="REPLACE_BACKGROUND",
                target=f"Background → {target_background}",
                method=(
                    f"Replace existing background ({ctx.background.color}) with "
                    f"{target_background}. Adjust edge transition to match new "
                    "background lighting context."
                ),
                constraints=[
                    "Match shadow direction and softness to new background lighting",
                    "Preserve any product reflections that depend on background",
                    "No color spill from old background onto product edges",
                ],
                priority=2,
            ),
        ]

        return EditingPlan(
            image_context=ctx,
            instructions=instructions,
            quality_requirements=QUALITY_REQUIREMENTS,
            preservation_notes=preservation_notes,
        )

    def plan_custom(self, ctx: ImageContext, request: str) -> EditingPlan:
        preservation_notes = _build_preservation_notes(ctx)
        context_summary = _build_context_summary(ctx)

        system_prompt = f"""\
You are an expert Ecommerce Image Editing Planner.

Given an image analysis context and an editing request, generate a precise editing plan.

ABSOLUTE CONSTRAINTS (never violate):
{chr(10).join(f"- Preserve {attr}" for attr in PRESERVATION_ATTRIBUTES)}

IMAGE CONTEXT:
{context_summary}

Return a JSON array of editing instructions with this schema:
[
  {{
    "operation": "OPERATION_NAME",
    "target": "what to edit",
    "method": "how to perform the edit",
    "constraints": ["constraint1", "constraint2"],
    "priority": 1
  }}
]

Return ONLY valid JSON. No markdown, no explanation.
"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": f"Editing request: {request}",
                }
            ],
        )

        import json
        import re

        raw = response.content[0].text
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip(), flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned.strip(), flags=re.MULTILINE)
        data = json.loads(cleaned)

        instructions = [
            EditingInstruction(
                operation=item.get("operation", "EDIT"),
                target=item.get("target", ""),
                method=item.get("method", ""),
                constraints=item.get("constraints", []),
                priority=item.get("priority", 1),
            )
            for item in data
        ]

        return EditingPlan(
            image_context=ctx,
            instructions=instructions,
            quality_requirements=QUALITY_REQUIREMENTS,
            preservation_notes=preservation_notes,
        )


def _build_context_summary(ctx: ImageContext) -> str:
    lines = [
        f"Product: {ctx.product.category} / {ctx.product.subtype}",
        f"Materials: {', '.join(ctx.materials.types)}",
        f"Finish: {', '.join(ctx.materials.finish_types)}",
        f"Primary colors: {', '.join(ctx.colors.primary)}",
        f"Camera angle: {ctx.photography.camera_angle}",
        f"Lighting: {ctx.photography.lighting_setup}",
        f"Background: {ctx.background.color} — {ctx.background.texture}",
        f"Branding present: {ctx.branding.has_branding()}",
    ]
    if ctx.branding.has_branding():
        lines.append(f"Branding items: {'; '.join(ctx.branding.summary())}")
    return "\n".join(lines)
