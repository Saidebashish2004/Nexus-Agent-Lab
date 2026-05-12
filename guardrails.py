import logging
from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass
from pydantic import BaseModel, Field, field_validator, ConfigDict

# Configure logging for the Transparency Index (Success Metric #3)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NEXUS-Sentinel")

class InverterMode(str, Enum):
    CHARGE = "CHARGE"
    DISCHARGE = "DISCHARGE"
    IDLE = "IDLE"
    GRID_TIE_DEFAULT = "GRID_TIE_DEFAULT"

class PhysicalConstraints(BaseModel):
    """
    Pydantic V2 model defining the hard physical limits of the microgrid.
    Enforces SoC 10%-95% as per Project NEXUS safety specifications.
    """
    model_config = ConfigDict(frozen=True)

    min_soc: float = Field(default=0.10, description="Minimum State of Charge (10%)")
    max_soc: float = Field(default=0.95, description="Maximum State of Charge (95%)")
    max_discharge_rate_kw: float = Field(default=10.0)
    max_charge_rate_kw: float = Field(default=7.5)
    hysteresis_buffer: float = Field(default=0.05, description="5% threshold to prevent agentic ping-pong")

    @field_validator("min_soc", "max_soc")
    @classmethod
    def validate_soc_bounds(cls, v: float) -> float:
        if not 0 <= v <= 1.0:
            raise ValueError("SoC must be between 0 and 1")
        return v

@dataclass(frozen=True)
class GridState:
    """
    Represents the 'Hard Sync' physical state from MCP Tools.
    Used to overwrite LangGraph state every 30 seconds.
    """
    current_soc: float
    current_load_kw: float
    solar_production_kw: float
    grid_active: bool  # True = Grid-Tie, False = Island Mode/Grid-Down
    last_commanded_soc: float

class InverterAction(BaseModel):
    """Schema for proposed LLM actions."""
    mode: InverterMode
    target_kw: float
    reasoning_trace: str = Field(..., description="Chain-of-Thought link for auditing")

def guardrail_proxy(
    proposed_action: InverterAction, 
    current_state: GridState, 
    constraints: PhysicalConstraints = PhysicalConstraints()
) -> InverterAction:
    """
    Safety Interlock Middleware: Intercepts LLM actions and validates them 
    against physical heuristics before hardware execution.
    """
    
    # 1. Initialize Safe Default
    safe_action = InverterAction(
        mode=InverterMode.GRID_TIE_DEFAULT,
        target_kw=0.0,
        reasoning_trace="SAFETY_OVERRIDE: Defaulting to safe grid-tie mode."
    )

    try:
        # 2. SoC Boundary Validation (10% - 95%)
        if current_state.current_soc <= constraints.min_soc and proposed_action.mode == InverterMode.DISCHARGE:
            logger.warning(f"Guardrail Triggered: SoC {current_state.current_soc} at/below minimum.")
            return safe_action

        if current_state.current_soc >= constraints.max_soc and proposed_action.mode == InverterMode.CHARGE:
            logger.warning(f"Guardrail Triggered: SoC {current_state.current_soc} at/above maximum.")
            return safe_action

        # 3. Grid-Down Safety (Non-Island Mode Discharge Prevention)
        if not current_state.grid_active and proposed_action.mode == InverterMode.DISCHARGE:
            logger.error("Critical Safety Violation: Attempted discharge during grid-down event.")
            return safe_action

        # 4. Hysteresis & Oscillation Control (±5% Threshold)
        soc_delta = abs(current_state.current_soc - current_state.last_commanded_soc)
        if soc_delta < constraints.hysteresis_buffer and proposed_action.mode != InverterMode.IDLE:
            # If change is marginal, maintain current state to prevent 'agentic ping-pong'
            logger.info("Hysteresis Control: Marginal state change detected. Suppressing command.")
            return InverterAction(
                mode=InverterMode.IDLE,
                target_kw=0.0,
                reasoning_trace="HYSTERESIS_CONTROL: Change below 5% threshold."
            )

        # 5. Rate Limiting
        if proposed_action.mode == InverterMode.CHARGE:
            validated_kw = min(proposed_action.target_kw, constraints.max_charge_rate_kw)
        elif proposed_action.mode == InverterMode.DISCHARGE:
            validated_kw = min(proposed_action.target_kw, constraints.max_discharge_rate_kw)
        else:
            validated_kw = 0.0

        # If all checks pass, return the validated action
        return InverterAction(
            mode=proposed_action.mode,
            target_kw=validated_kw,
            reasoning_trace=proposed_action.reasoning_trace
        )

    except Exception as e:
        logger.critical(f"Guardrail System Failure: {str(e)}. Reverting to Default Mode.")
        return safe_action

# --- Example Usage for Integration Testing ---
if __name__ == "__main__":
    # Mocking a scenario: LLM wants to discharge while battery is low (11%)
    # but close to the 10% limit, testing hysteresis and safety.
    current_physical_state = GridState(
        current_soc=0.11, 
        current_load_kw=5.2, 
        solar_production_kw=0.0, 
        grid_active=True,
        last_commanded_soc=0.15
    )

    llm_proposal = InverterAction(
        mode=InverterMode.DISCHARGE,
        target_kw=5.0,
        reasoning_trace="COT-99283: High market price detected, discharging for profit."
    )

    final_command = guardrail_proxy(llm_proposal, current_physical_state)
    print(f"\nFinal Execution Command: {final_command.mode}")
    print(f"Reason: {final_command.reasoning_trace}")