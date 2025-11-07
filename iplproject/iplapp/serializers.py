from rest_framework import serializers

class MatchesPerYearSerializer(serializers.Serializer):
    season = serializers.IntegerField()
    matches_played = serializers.IntegerField()


class MatchesWonByTeamSerializer(serializers.Serializer):
    season = serializers.IntegerField()
    winner = serializers.CharField()
    matches_won = serializers.IntegerField()


class ExtraRunsConcededSerializer(serializers.Serializer):
    bowling_team = serializers.CharField()
    extra_runs = serializers.IntegerField()


class TopEconomicalBowlerSerializer(serializers.Serializer):
    bowler = serializers.CharField()
    economy = serializers.FloatField()


class MatchesPlayedVsWonSerializer(serializers.Serializer):
    team = serializers.CharField()
    matches_played = serializers.IntegerField()
    matches_won = serializers.IntegerField()


class YearInputSerializer(serializers.Serializer):
    year = serializers.IntegerField(required=True)