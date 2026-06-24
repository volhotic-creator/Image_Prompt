from unittest.mock import MagicMock, patch

from src.editor import EditingPlanner, _build_context_summary
from src.models import BrandingInfo, ImageContext, ProductInfo
from tests.test_models import make_full_context


class TestEditingPlanner:
    def test_plan_branding_removal_no_branding(self):
        ctx = make_full_context()
        ctx.branding = BrandingInfo()  # clear all branding
        planner = EditingPlanner()
        plan = planner.plan_branding_removal(ctx)
        assert plan.instructions == []
        assert plan.quality_requirements

    def test_plan_branding_removal_generates_instructions(self):
        ctx = make_full_context()
        assert ctx.branding.has_branding()
        planner = EditingPlanner()
        plan = planner.plan_branding_removal(ctx)
        assert len(plan.instructions) > 0
        for instr in plan.instructions:
            assert instr.operation == "REMOVE_BRANDING"
            assert instr.constraints

    def test_plan_background_replacement(self):
        ctx = make_full_context()
        planner = EditingPlanner()
        plan = planner.plan_background_replacement(ctx, "light grey gradient")
        ops = [i.operation for i in plan.instructions]
        assert "ISOLATE_PRODUCT" in ops
        assert "REPLACE_BACKGROUND" in ops

    def test_plan_background_replacement_has_target_bg(self):
        ctx = make_full_context()
        planner = EditingPlanner()
        plan = planner.plan_background_replacement(ctx, "pure black")
        replace_step = next(i for i in plan.instructions if i.operation == "REPLACE_BACKGROUND")
        assert "pure black" in replace_step.target

    def test_preservation_notes_include_product(self):
        ctx = make_full_context()
        planner = EditingPlanner()
        plan = planner.plan_branding_removal(ctx)
        assert any("Power Tool" in note for note in plan.preservation_notes)


class TestBuildContextSummary:
    def test_includes_product_info(self):
        ctx = make_full_context()
        summary = _build_context_summary(ctx)
        assert "Power Tool" in summary
        assert "Cordless Drill" in summary

    def test_includes_branding_flag(self):
        ctx = make_full_context()
        summary = _build_context_summary(ctx)
        assert "True" in summary

    def test_no_branding_flag(self):
        ctx = make_full_context()
        ctx.branding = BrandingInfo()
        summary = _build_context_summary(ctx)
        assert "False" in summary
