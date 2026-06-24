import json

from src.editor import EditingPlanner
from src.models import BrandingInfo, EditingInstruction, EditingPlan
from src.reporter import export_json, format_analysis_report, format_editing_plan
from tests.test_models import make_full_context


class TestFormatAnalysisReport:
    def test_report_contains_sections(self):
        ctx = make_full_context()
        report = format_analysis_report(ctx)
        for section in ["PRODUCT", "VISUAL STRUCTURE", "MATERIALS", "COLORS",
                        "BRANDING", "PHOTOGRAPHY", "BACKGROUND", "IMAGE QUALITY"]:
            assert section in report

    def test_report_contains_product_info(self):
        ctx = make_full_context()
        report = format_analysis_report(ctx)
        assert "Power Tool" in report
        assert "Cordless Drill" in report

    def test_report_shows_branding_items(self):
        ctx = make_full_context()
        report = format_analysis_report(ctx)
        assert "DEWALT" in report

    def test_report_no_branding_message(self):
        ctx = make_full_context()
        ctx.branding = BrandingInfo()
        report = format_analysis_report(ctx)
        assert "None detected" in report


class TestFormatEditingPlan:
    def _make_plan(self):
        ctx = make_full_context()
        return EditingPlan(
            image_context=ctx,
            instructions=[
                EditingInstruction(
                    operation="REMOVE_BRANDING",
                    target="DEWALT logo",
                    method="Content-aware inpainting",
                    constraints=["Preserve surface"],
                    priority=1,
                )
            ],
            quality_requirements=["Marketplace-ready quality"],
            preservation_notes=["Preserve geometry"],
        )

    def test_plan_contains_instructions(self):
        plan = self._make_plan()
        output = format_editing_plan(plan)
        assert "REMOVE_BRANDING" in output
        assert "DEWALT logo" in output

    def test_plan_contains_quality_requirements(self):
        plan = self._make_plan()
        output = format_editing_plan(plan)
        assert "Marketplace-ready quality" in output

    def test_empty_plan_shows_no_edits(self):
        ctx = make_full_context()
        plan = EditingPlan(
            image_context=ctx,
            instructions=[],
            quality_requirements=[],
            preservation_notes=[],
        )
        output = format_editing_plan(plan)
        assert "No edits required" in output


class TestExportJson:
    def test_export_json_has_analysis(self):
        ctx = make_full_context()
        raw = export_json(ctx)
        data = json.loads(raw)
        assert "analysis" in data
        assert "editing_plan" not in data

    def test_export_json_with_plan(self):
        ctx = make_full_context()
        planner = EditingPlanner()
        plan = planner.plan_branding_removal(ctx)
        raw = export_json(ctx, plan)
        data = json.loads(raw)
        assert "analysis" in data
        assert "editing_plan" in data
        assert "instructions" in data["editing_plan"]

    def test_export_json_is_valid(self):
        ctx = make_full_context()
        raw = export_json(ctx)
        parsed = json.loads(raw)
        assert isinstance(parsed, dict)
