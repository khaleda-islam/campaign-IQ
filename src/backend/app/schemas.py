"""Explicit schemas for the CampaignIQ API contract."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class HealthResponse(BaseModel):
    """API service readiness only; this does not assert model readiness."""

    status: Literal["ok"] = Field(description="The API process is responding.")
    service: Literal["campaigniq-api"] = Field(description="Service identifier.")
    readiness: Literal["ready"] = Field(
        description="API readiness; model availability is not checked by this endpoint."
    )


class PredictionRequest(BaseModel):
    """Required feature input in the approved US-02 feature order.

    To represent no prior contact, provide ``pdays=-1``, ``previous=0``, and
    ``poutcome="unknown"`` together. ``poutcome="unknown"`` alone does not
    establish that there was no prior contact.
    """

    model_config = ConfigDict(extra="forbid")

    age: Annotated[int, Field(strict=True, ge=18, le=95, description="Integer age; provisional bounds 18–95.")]
    job: Literal[
        "admin.",
        "blue-collar",
        "entrepreneur",
        "housemaid",
        "management",
        "retired",
        "self-employed",
        "services",
        "student",
        "technician",
        "unemployed",
        "unknown",
    ]
    marital: Literal["divorced", "married", "single"]
    education: Literal["primary", "secondary", "tertiary", "unknown"]
    default: Literal["yes", "no"]
    balance: Annotated[
        int,
        Field(strict=True, ge=-8019, le=102127, description="Integer balance in euros; provisional bounds -8019–102127."),
    ]
    housing: Literal["yes", "no"]
    loan: Literal["yes", "no"]
    contact: Literal["cellular", "telephone", "unknown"]
    pdays: Annotated[
        int,
        Field(
            strict=True,
            ge=-1,
            le=871,
            description="Integer days since prior contact; -1 or 1–871 (provisional).",
        ),
    ]
    previous: Annotated[int, Field(strict=True, ge=0, le=275, description="Prior-campaign contact count; provisional bounds 0–275.")]
    poutcome: Literal["unknown", "failure", "other", "success"]

    @model_validator(mode="after")
    def validate_pdays_and_no_history_sentinel(self) -> "PredictionRequest":
        if self.pdays == 0:
            raise ValueError("pdays must be -1 or an integer from 1 through 871.")
        if self.pdays == -1 and (
            self.previous != 0 or self.poutcome != "unknown"
        ):
            raise ValueError(
                "When pdays is -1 (no prior contact), previous must be 0 "
                "and poutcome must be 'unknown'."
            )
        return self


class PredictionResponse(BaseModel):
    """Documented future prediction response; probabilities are not calibrated."""

    model_config = ConfigDict(extra="forbid")

    prediction: Literal["no", "yes"] = Field(
        description="Predicted target label: 'no' or 'yes'."
    )
    probability: Annotated[
        float,
        Field(
            strict=True,
            ge=0,
            le=1,
            description=(
                "Model output P(yes), between 0 and 1 inclusive. "
                "Calibration has not been established."
            ),
        ),
    ]
