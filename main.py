from fastapi import FastAPI
from pydantic import BaseModel, Field
from datetime import date
from typing import Literal

app = FastAPI()

class MatchCreate(BaseModel):
    opponent: str = Field(..., min_length=1)
    my_score: int = Field(..., ge=0)
    opponent_score: int = Field(..., ge=0)
    date: date


class Match(BaseModel):
    id: int
    opponent: str
    my_score: int
    opponent_score: int
    date: date
    result: Literal["win", "loss"]


matches = []

@app.get("/")
def root():
    return {"message": "Badminton API running"}


@app.get("/stats")
def get_stats():
    total_matches = len(matches)

    if total_matches == 0:
        return {
            "total_matches": 0,
            "wins": 0,
            "losses": 0,
            "win_percentage": 0
        }

    wins = sum(1 for m in matches if m.result == "win")
    losses = total_matches - wins
    win_percentage = round((wins / total_matches) * 100, 2)

    return {
        "total_matches": total_matches,
        "wins": wins,
        "losses": losses,
        "win_percentage": win_percentage
    }

@app.post("/matches", response_model=Match)
def create_match(match: MatchCreate):
    
    # Prevent ties
    if match.my_score == match.opponent_score:
        return {"error": "Badminton matches cannot end in a tie"}

    # Determine result
    result = "win" if match.my_score > match.opponent_score else "loss"

    new_match = Match(
        id=len(matches) + 1,
        opponent=match.opponent,
        my_score=match.my_score,
        opponent_score=match.opponent_score,
        date=match.date,
        result=result
    )

    matches.append(new_match)

    return new_match
