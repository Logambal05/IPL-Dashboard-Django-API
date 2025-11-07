import os
from drf_yasg.utils import swagger_auto_schema
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Count, Sum, FloatField, ExpressionWrapper, F
from django.core.cache import cache
from .models import Match, Delivery
from .serializers import (
    MatchesPerYearSerializer, MatchesWonByTeamSerializer, ExtraRunsConcededSerializer,
    TopEconomicalBowlerSerializer, MatchesPlayedVsWonSerializer, YearInputSerializer
)


class MatchesPerYear(APIView):
    def get(self, request):
        cache_key = os.getenv("MATCHES_PER_YEAR_CACHE_KEY")
        cache_data = cache.get(cache_key)

        if cache_data is None:
            print("Data Missing in cache. Fetching from DB for MatchesPerYear")
            queryset = Match.objects.values("season").annotate(matches_played=Count("id")).order_by("season")
            serializer = MatchesPerYearSerializer(queryset, many=True)
            data = serializer.data
            cache.set(cache_key, data, timeout=3600)
        else:
            print("Data Accessed from Cache for MatchesPerYear")
            data = cache_data

        return Response({"status": "success", "data": data}, status=status.HTTP_200_OK)


class MatchesWonByTeam(APIView):
    def get(self, request):
        cache_key = os.getenv("MATCHES_WON_BY_TEAM_CACHE_KEY")
        cache_data = cache.get(cache_key)

        if cache_data is None:
            print("Data Missing in cache. Fetching from DB for MatchesWonByTeam")
            queryset = (
                Match.objects.exclude(winner='').values('season', 'winner')
                .annotate(matches_won=Count('id'))
                .order_by('season', 'winner')
            )
            serializer = MatchesWonByTeamSerializer(queryset, many=True)
            data = serializer.data
            cache.set(cache_key, data, timeout=3600)
        else:
            print("Data Accessed from Cache for MatchesWonByTeam")
            data = cache_data

        return Response({"status": "success", "data": data}, status=status.HTTP_200_OK)


class ExtraRuns(APIView):
    @swagger_auto_schema(request_body=YearInputSerializer,
                         responses={200: ExtraRunsConcededSerializer(many=True)})
    def post(self, request):
        year = request.data.get('year')
        if not year:
            return Response({'error': 'year parameter is required'}, status=400)

        cache_key = f"EXTRA_RUNS_{year}"
        cache_data = cache.get(cache_key)

        if cache_data is None:
            print(f"Data Missing in cache. Fetching from DB for ExtraRuns for year {year}")
            queryset = (
                Delivery.objects.filter(match__season=year)
                .values('bowling_team')
                .annotate(extra_runs=Sum('extra_runs'))
                .order_by('-extra_runs')
            )
            serializer = ExtraRunsConcededSerializer(queryset, many=True)
            data = serializer.data
            cache.set(cache_key, data, timeout=3600)
        else:
            print(f"Data Accessed from Cache for ExtraRuns for year {year}")
            data = cache_data

        return Response({"status": "success", "data": data}, status=status.HTTP_200_OK)


class TopEconomicalBowlers(APIView):
    @swagger_auto_schema(request_body=YearInputSerializer,
                         responses={200: TopEconomicalBowlerSerializer(many=True)})
    def post(self, request):
        year = request.data.get('year')
        if not year:
            return Response({'error': 'year parameter is required'}, status=400)

        cache_key = f"TOP_ECONOMICAL_BOWLERS_{year}"
        cache_data = cache.get(cache_key)

        if cache_data is None:
            print(f"Data Missing in cache. Fetching from DB for TopEconomicalBowlers for year {year}")
            deliveries = Delivery.objects.filter(match__season=year)
            queryset = (
                deliveries.values('bowler')
                .annotate(total_runs=Sum('total_runs'), balls=Count('id'))
                .annotate(
                    economy=ExpressionWrapper(
                        (F('total_runs') * 6.0) / F('balls'),
                        output_field=FloatField()
                    )
                )
                .order_by('economy')[:10]
            )
            for q in queryset:
                q['economy'] = round(q['economy'], 2)

            serializer = TopEconomicalBowlerSerializer(queryset, many=True)
            data = serializer.data
            cache.set(cache_key, data, timeout=3600)
        else:
            print(f"Data Accessed from Cache for TopEconomicalBowlers for year {year}")
            data = cache_data

        return Response({"status": "success", "data": data}, status=status.HTTP_200_OK)


class MatchesPlayedVsWon(APIView):
    @swagger_auto_schema(request_body=YearInputSerializer,
                         responses={200: MatchesPlayedVsWonSerializer(many=True)})
    def post(self, request):
        year = request.data.get('year')
        if not year:
            return Response({'error': 'year parameter is required'}, status=400)

        cache_key = f"MATCHES_PLAYED_VS_WON_{year}"
        cache_data = cache.get(cache_key)

        if cache_data is None:
            print(f"Data Missing in cache. Fetching from DB for MatchesPlayedVsWon for year {year}")
            team1 = Match.objects.filter(season=year).values('team1').annotate(count=Count('id'))
            team2 = Match.objects.filter(season=year).values('team2').annotate(count=Count('id'))

            played = {}
            for t in team1:
                played[t['team1']] = played.get(t['team1'], 0) + t['count']
            for t in team2:
                played[t['team2']] = played.get(t['team2'], 0) + t['count']

            won = (
                Match.objects.filter(season=year)
                .exclude(winner='')
                .values('winner')
                .annotate(count=Count('id'))
            )
            won_dict = {w['winner']: w['count'] for w in won}

            data = [
                {'team': team, 'matches_played': played[team], 'matches_won': won_dict.get(team, 0)}
                for team in played.keys()
            ]

            serializer = MatchesPlayedVsWonSerializer(data, many=True)
            final_data = serializer.data
            cache.set(cache_key, final_data, timeout=3600)
        else:
            print(f"Data Accessed from Cache for MatchesPlayedVsWon for year {year}")
            final_data = cache_data

        return Response({"status": "success", "data": final_data}, status=status.HTTP_200_OK)
