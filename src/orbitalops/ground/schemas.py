from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ApiModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
    )


class HealthResponse(ApiModel):
    service: Literal["orbitalops-ground"]
    status: Literal["ok"]


class SpacecraftStateResponse(ApiModel):
    elapsed_seconds: int = Field(ge=0)
    battery_percent: float = Field(ge=0, le=100)
    temperature_c: float = Field(ge=-273.15)
    mode: Literal["NORMAL", "LOW_POWER"]


class RecordingResponse(ApiModel):
    source: Literal["recorded_csv"]
    is_live: Literal[False]
    record_count: int = Field(ge=1)
    states: list[SpacecraftStateResponse] = Field(min_length=1)

    @model_validator(mode="after")
    def check_record_count(self):
        if self.record_count != len(self.states):
            raise ValueError(
                "record_count must equal the number of states"
            )

        return self