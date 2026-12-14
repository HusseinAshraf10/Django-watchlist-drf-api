from rest_framework import serializers
from django.utils.timezone import now
from watchlist_app.models import WatchList, StreamPlatform, Review


class ReviewSerializer(serializers.ModelSerializer):
    user_review = serializers.StringRelatedField(read_only=True)
    watchlist_title = serializers.CharField(source='watchlist.title', read_only=True)

    class Meta:
        model = Review
        fields = "__all__"
        read_only_fields = ["watchlist"]


class WatchListSerializer(serializers.ModelSerializer):
    platform_name = serializers.CharField(source="platform.name", read_only=True)
    class Meta:
        model = WatchList
        fields = "__all__"
        read_only_fields = ["avg_rating", "number_ratings"]


class StreamPlatformSerializer(serializers.ModelSerializer):
    # watchlist = WatchListSerializer(many=True, read_only=True)
    watchlist = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = StreamPlatform
        fields = "__all__"