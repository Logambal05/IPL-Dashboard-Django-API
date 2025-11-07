from django.urls import path
from .views import MatchesPerYear, MatchesWonByTeam, ExtraRuns, TopEconomicalBowlers, MatchesPlayedVsWon


urlpatterns = [
    path('matches-per-year/', MatchesPerYear.as_view()),
    path('matches-won-by-team/', MatchesWonByTeam.as_view()),
    path('extra-runs/', ExtraRuns.as_view()),
    path('top-economical-bowlers/', TopEconomicalBowlers.as_view()),
    path('matches-played-vs-won/', MatchesPlayedVsWon.as_view()),
]
