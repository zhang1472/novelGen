from pydantic import BaseModel, Field
from typing import List


class BigFiveTraits(BaseModel):
    openness: float = Field(
        0.5, description="Inventive/curious vs. consistent/cautious"
    )
    conscientiousness: float = Field(
        0.5, description="Efficient/organized vs. easy-going/careless"
    )
    extraversion: float = Field(
        0.5, description="Outgoing/energetic vs. solitary/reserved"
    )
    agreeableness: float = Field(
        0.5, description="Friendly/compassionate vs. challenging/detached"
    )
    neuroticism: float = Field(
        0.5, description="Sensitive/nervous vs. secure/confident"
    )


class CharacterVoice(BaseModel):
    speech_patterns: List[str] = Field(
        default_factory=list,
        description="E.g., 'stutters when nervous', 'uses formal language'",
    )


class CharacterProfile(BaseModel):
    name: str
    traits: BigFiveTraits = Field(default_factory=BigFiveTraits)
    voice: CharacterVoice = Field(default_factory=CharacterVoice)
    hidden_agenda: str = ""
