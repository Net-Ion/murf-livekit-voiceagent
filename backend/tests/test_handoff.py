import os
import sys
import pytest
from livekit.agents import AgentSession, inference, llm

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "src"))
from agent import Assistant, GovernmentSchemeSpecialist
import scheme_service


def _llm() -> llm.LLM:
    return inference.LLM(model="google/gemini-2.5-flash")


# --- UNIT TESTS FOR SCHEME SERVICE ---

def test_scheme_service_pmegp_manufacturing():
    res = scheme_service.get_pmegp_details(
        business_type="manufacturing",
        project_cost=2500000,
        category="General",
        location_type="urban",
    )
    assert res["scheme"] == "Prime Minister's Employment Generation Programme (PMEGP)"
    assert res["sector"] == "Manufacturing"
    assert res["subsidy_percentage"] == "15%"
    assert res["estimated_subsidy_amount"] == 375000.0


def test_scheme_service_pmegp_special_rural():
    res = scheme_service.get_pmegp_details(
        business_type="textile unit",
        project_cost=1000000,
        category="Women",
        location_type="rural",
    )
    assert res["subsidy_percentage"] == "35%"
    assert res["estimated_subsidy_amount"] == 350000.0


def test_scheme_service_standup_india():
    eligible_res = scheme_service.get_standup_india_details(
        category="Women",
        loan_amount=2500000,
        is_greenfield=True,
    )
    assert eligible_res["eligibility_status"] == "Eligible"

    ineligible_res = scheme_service.get_standup_india_details(
        category="General",
        loan_amount=2500000,
        is_greenfield=True,
    )
    assert ineligible_res["eligibility_status"] == "Ineligible"


def test_scheme_service_cgtmse():
    res = scheme_service.get_cgtmse_details(loan_amount=1500000, category="General")
    assert res["scheme"] == "Credit Guarantee Fund Trust for Micro and Small Enterprises (CGTMSE)"
    assert res["max_guarantee_limit"] == 50000000


def test_scheme_service_comparison():
    res = scheme_service.compare_government_schemes(
        business_type="Manufacturing",
        loan_amount=2000000,
        category="Women",
        age=30,
        location_type="rural",
    )
    assert "Stand-Up India" in res["recommended_scheme"] or "PMEGP" in res["recommended_scheme"]
    assert "MUDRA (PMMY)" in res["comparison_matrix"]
    assert "PMEGP" in res["comparison_matrix"]
    assert "Stand-Up India" in res["comparison_matrix"]
    assert "CGTMSE" in res["comparison_matrix"]


# --- INTEGRATION TESTS FOR AGENT HANDOFF ---

@pytest.mark.asyncio
async def test_main_agent_direct_mudra_no_handoff() -> None:
    """Path 1: Main agent answers direct MUDRA query directly without handoff."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        await session.start(Assistant())

        result = await session.run(user_input="What documents are required for a MUDRA loan?")

        await (
            result.expect.next_event()
            .is_message(role="assistant")
            .judge(
                llm_inst,
                intent="""
                Answers the user's question regarding documents required for a MUDRA loan.
                Provides document checklist details or asks clarifying questions about loan category (Shishu, Kishor, Tarun).
                """,
            )
        )


@pytest.mark.asyncio
async def test_specialist_handoff_trigger() -> None:
    """Path 2: Main agent triggers handoff for scheme comparison queries."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        await session.start(Assistant())

        result = await session.run(
            user_input="Which is better for my manufacturing business, PMEGP or MUDRA?"
        )

        await (
            result.expect.next_event()
            .is_message(role="assistant")
            .judge(
                llm_inst,
                intent="""
                States that it will connect or transfer the user to the Government Scheme Specialist for detailed scheme guidance.
                """,
            )
        )


@pytest.mark.asyncio
async def test_specialist_agent_introduction() -> None:
    """Specialist agent introduces itself upon receiving scheme query."""
    async with (
        _llm() as llm_inst,
        AgentSession(llm=llm_inst) as session,
    ):
        specialist = GovernmentSchemeSpecialist()
        await session.start(specialist)

        result = await session.run(
            user_input="Which government scheme is best for my business?"
        )

        await (
            result.expect.next_event()
            .is_message(role="assistant")
            .judge(
                llm_inst,
                intent="""
                Introduces itself as the Government Scheme Specialist and offers to help compare government schemes or choose the best option.
                """,
            )
        )
