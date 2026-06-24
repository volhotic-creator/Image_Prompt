from src.models import (
    BrandingInfo,
    ColorInfo,
    EditingInstruction,
    EditingPlan,
    ImageContext,
    MaterialInfo,
    PhotographyInfo,
    ProductInfo,
    VisualStructure,
    BackgroundInfo,
    ImageQuality,
)


def make_full_context() -> ImageContext:
    ctx = ImageContext()
    ctx.product = ProductInfo(
        category="Power Tool",
        subtype="Cordless Drill",
        quantity="1",
        function="Drilling and fastening",
    )
    ctx.visual_structure = VisualStructure(
        shape="Pistol-grip with cylindrical chuck",
        proportions="Tall body, balanced grip",
        symmetry="Bilateral",
        dimensions_estimate="~25cm tall, ~18cm deep",
    )
    ctx.materials = MaterialInfo(
        types=["ABS plastic", "rubber grip", "metal chuck"],
        surface_characteristics=["matte body", "textured grip", "polished chuck"],
        finish_types=["matte", "textured", "polished metal"],
    )
    ctx.colors = ColorInfo(
        primary=["black", "yellow"],
        secondary=["grey"],
        accent=["red LED indicator"],
    )
    ctx.branding = BrandingInfo(
        logos=["DEWALT logo on body"],
        brand_names=["DEWALT"],
        printed_text=["Model DCD771C2", "20V MAX"],
        model_numbers=["DCD771C2"],
    )
    ctx.photography = PhotographyInfo(
        camera_angle="3/4 front-left",
        camera_distance="medium close-up",
        perspective="slight downward",
        lens_characteristics="moderate telephoto, minimal distortion",
        lighting_setup="soft box left, fill right",
        shadow_characteristics="soft drop shadow below",
    )
    ctx.background = BackgroundInfo(
        color="pure white",
        texture="seamless studio sweep",
        gradients="subtle grey gradient at base",
        reflections="faint reflection on surface",
    )
    ctx.quality = ImageQuality(
        resolution_estimate="high (approx 3000x3000px)",
        sharpness="sharp throughout",
        noise_level="minimal",
        compression_artifacts="none",
    )
    return ctx


class TestBrandingInfo:
    def test_has_branding_true(self):
        b = BrandingInfo(logos=["DEWALT logo"], brand_names=["DEWALT"])
        assert b.has_branding() is True

    def test_has_branding_false(self):
        b = BrandingInfo()
        assert b.has_branding() is False

    def test_summary_lists_all_items(self):
        b = BrandingInfo(
            logos=["X logo"],
            brand_names=["X brand"],
            serial_numbers=["SN12345"],
        )
        summary = b.summary()
        assert any("X logo" in s for s in summary)
        assert any("X brand" in s for s in summary)
        assert any("SN12345" in s for s in summary)

    def test_summary_empty_when_no_branding(self):
        b = BrandingInfo()
        assert b.summary() == []


class TestImageContext:
    def test_to_dict_structure(self):
        ctx = make_full_context()
        d = ctx.to_dict()
        assert "product" in d
        assert "branding" in d
        assert d["branding"]["has_branding"] is True
        assert len(d["branding"]["summary"]) > 0

    def test_to_dict_product_fields(self):
        ctx = make_full_context()
        d = ctx.to_dict()
        assert d["product"]["category"] == "Power Tool"
        assert d["product"]["subtype"] == "Cordless Drill"

    def test_colors_preserved(self):
        ctx = make_full_context()
        d = ctx.to_dict()
        assert "black" in d["colors"]["primary"]
        assert "yellow" in d["colors"]["primary"]


class TestEditingPlan:
    def test_to_prompt_contains_steps(self):
        ctx = make_full_context()
        instructions = [
            EditingInstruction(
                operation="REMOVE_BRANDING",
                target="DEWALT logo on body",
                method="Content-aware inpainting",
                constraints=["Preserve surface texture"],
                priority=1,
            )
        ]
        plan = EditingPlan(
            image_context=ctx,
            instructions=instructions,
            quality_requirements=["Marketplace-ready quality"],
            preservation_notes=["Preserve product geometry"],
        )
        prompt = plan.to_prompt()
        assert "REMOVE_BRANDING" in prompt
        assert "DEWALT logo on body" in prompt
        assert "Marketplace-ready quality" in prompt
        assert "Preserve product geometry" in prompt

    def test_to_prompt_empty_instructions(self):
        ctx = make_full_context()
        plan = EditingPlan(
            image_context=ctx,
            instructions=[],
            quality_requirements=["Quality A"],
            preservation_notes=["Note B"],
        )
        prompt = plan.to_prompt()
        assert "EDITING INSTRUCTIONS" in prompt
