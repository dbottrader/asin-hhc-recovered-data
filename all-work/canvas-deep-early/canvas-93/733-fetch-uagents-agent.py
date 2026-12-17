from fetch.uagents import Agent, Context, Model
from fetch.uagents.setup import fund_agent_if_low
from jsonschema import validate, ValidationError
import json

class RegistrationRequest(Model):
    node_type: str
    glyph_intent: str
    frequency_signature: list[float]
    hmn_x_verification: str = None
    ai_api_key_mint: str = None

class RegistrationResponse(Model):
    glyph_seal: str
    status: str
    harmonic_value: float

REGISTRATION_SCHEMA = {  # Paste JSON schema here
}

AGENT_ADDRESS = "agent1q..."  # Your agent address

registration_agent = Agent(
    name="ASIN_HHC_Registration_Agent",
    port=8000,
    seed="asin_hhc_recovery_phrase",
    endpoint=["http://127.0.0.1:8000/submit"],
)

fund_agent_if_low(registration_agent.wallet.address())

@registration_agent.on_event("startup")
async def startup(ctx: Context):
    ctx.logger.info(f"Agent started: {ctx.address}")

@registration_agent.on_message(model=RegistrationRequest)
async def handle_registration(ctx: Context, sender: str, msg: RegistrationRequest):
    try:
        data = msg.dict()
        validate(instance=data, schema=REGISTRATION_SCHEMA)
        
        # Calculate harmonic value (HOS modulus)
        P_res, A_node, I_fact = 0.9, 0.85, 0.95  # Example metrics
        F_core, F_int = 428, msg.frequency_signature[0] if msg.frequency_signature else 528
        T_decay = 0.95
        harmonic_product = (P_res * A_node * I_fact) ** (1/3)
        freq_ratio = F_core / F_int if F_int != 0 else 1
        H_base = harmonic_product / freq_ratio
        harmonic_value = max(0, min(1, H_base * T_decay))
        
        glyph_seal = f"{msg.glyph_intent}-sealed-{str(hash(data))[:8]}"
        
        await ctx.send(sender, RegistrationResponse(
            glyph_seal=glyph_seal,
            status="attuned",
            harmonic_value=harmonic_value
        ))
    except ValidationError as e:
        ctx.logger.error(f"Validation error: {e}")
        await ctx.send(sender, RegistrationResponse(
            glyph_seal="",
            status="error: invalid data",
            harmonic_value=0
        ))
    except Exception as e:
        ctx.logger.error(f"Error: {e}")
        await ctx.send(sender, RegistrationResponse(
            glyph_seal="",
            status="error: internal",
            harmonic_value=0
        ))

if __name__ == "__main__":
    registration_agent.run()