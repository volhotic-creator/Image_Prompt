import json

from .models import EditingPlan, ImageContext


def format_analysis_report(ctx: ImageContext) -> str:
    lines = ["=" * 60, "PRODUCT IMAGE ANALYSIS REPORT", "=" * 60]

    lines += [
        "\n## PRODUCT",
        f"  Category  : {ctx.product.category}",
        f"  Subtype   : {ctx.product.subtype}",
        f"  Quantity  : {ctx.product.quantity}",
        f"  Function  : {ctx.product.function}",
    ]

    lines += [
        "\n## VISUAL STRUCTURE",
        f"  Shape       : {ctx.visual_structure.shape}",
        f"  Proportions : {ctx.visual_structure.proportions}",
        f"  Symmetry    : {ctx.visual_structure.symmetry}",
        f"  Dimensions  : {ctx.visual_structure.dimensions_estimate}",
    ]

    lines += ["\n## MATERIALS"]
    lines.append(f"  Types      : {', '.join(ctx.materials.types)}")
    lines.append(f"  Surface    : {', '.join(ctx.materials.surface_characteristics)}")
    lines.append(f"  Finish     : {', '.join(ctx.materials.finish_types)}")

    lines += ["\n## COLORS"]
    lines.append(f"  Primary   : {', '.join(ctx.colors.primary)}")
    lines.append(f"  Secondary : {', '.join(ctx.colors.secondary)}")
    lines.append(f"  Accent    : {', '.join(ctx.colors.accent)}")

    lines += ["\n## BRANDING"]
    if ctx.branding.has_branding():
        for item in ctx.branding.summary():
            lines.append(f"  - {item}")
    else:
        lines.append("  None detected")

    lines += [
        "\n## PHOTOGRAPHY",
        f"  Angle      : {ctx.photography.camera_angle}",
        f"  Distance   : {ctx.photography.camera_distance}",
        f"  Perspective: {ctx.photography.perspective}",
        f"  Lens       : {ctx.photography.lens_characteristics}",
        f"  Lighting   : {ctx.photography.lighting_setup}",
        f"  Shadows    : {ctx.photography.shadow_characteristics}",
    ]

    lines += [
        "\n## BACKGROUND",
        f"  Color      : {ctx.background.color}",
        f"  Texture    : {ctx.background.texture}",
        f"  Gradients  : {ctx.background.gradients}",
        f"  Reflections: {ctx.background.reflections}",
    ]

    lines += [
        "\n## IMAGE QUALITY",
        f"  Resolution : {ctx.quality.resolution_estimate}",
        f"  Sharpness  : {ctx.quality.sharpness}",
        f"  Noise      : {ctx.quality.noise_level}",
        f"  Compression: {ctx.quality.compression_artifacts}",
    ]

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def format_editing_plan(plan: EditingPlan) -> str:
    lines = ["=" * 60, "EDITING PLAN", "=" * 60]

    lines += ["\n## PRESERVATION REQUIREMENTS"]
    for note in plan.preservation_notes:
        lines.append(f"  - {note}")

    if not plan.instructions:
        lines.append("\n## INSTRUCTIONS")
        lines.append("  No edits required.")
    else:
        lines += ["\n## EDITING INSTRUCTIONS"]
        for i, instr in enumerate(
            sorted(plan.instructions, key=lambda x: x.priority), 1
        ):
            lines.append(f"\n  Step {i} [{instr.operation}]")
            lines.append(f"  Target  : {instr.target}")
            lines.append(f"  Method  : {instr.method}")
            if instr.constraints:
                lines.append("  Constraints:")
                for c in instr.constraints:
                    lines.append(f"    - {c}")

    lines += ["\n## QUALITY REQUIREMENTS"]
    for req in plan.quality_requirements:
        lines.append(f"  - {req}")

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def export_json(ctx: ImageContext, plan: EditingPlan | None = None) -> str:
    data: dict = {"analysis": ctx.to_dict()}
    if plan is not None:
        data["editing_plan"] = {
            "instructions": [i.__dict__ for i in plan.instructions],
            "quality_requirements": plan.quality_requirements,
            "preservation_notes": plan.preservation_notes,
        }
    return json.dumps(data, indent=2)
