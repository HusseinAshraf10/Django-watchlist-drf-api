from rest_framework import generics, status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework import filters

from watchlist_app.api.permissions import IsAdminOrreadOnly , IsReviewUserOrReadOnly
from watchlist_app.models import WatchList, StreamPlatform, Review
from watchlist_app.api.serializers import (WatchListSerializer,StreamPlatformSerializer,
                                           ReviewSerializer, StreamPlatformSerializer)
from watchlist_app.api.throttling import ReviewCreateThrottle, ReviewListThrottle
from watchlist_app.api.pagination import WatchListPagination

from django.db.models import Avg, Count
from django_filters.rest_framework import DjangoFilterBackend



class UserReview(generics.ListAPIView):
    # queryset = Review.objects.all()
        serializer_class = ReviewSerializer
        # permission_classes = [IsAuthenticated]
        # throttle_classes = [ReviewListThrottle, AnonRateThrottle]

        # def get_queryset(self):
        #     username = self.kwargs["username"]
        #     return Review.objects.filter(user_review__username=username)

        def get_queryset(self):
            username = self.request.query_params.get('username')
            if not username:
                return Review.objects.all()
            return Review.objects.filter(user_review__username=username)



class ReviewCreate(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]
    throttle_classes = [ReviewCreateThrottle]

    def get_queryset(self):
        return Review.objects.all()

    def perform_create(self, serializer):
        pk = self.kwargs.get("pk")
        movie = get_object_or_404(WatchList, pk=pk)
        user = self.request.user
        queryset_review = Review.objects.filter(watchlist=movie, user_review=user)

        if queryset_review.exists():
            raise ValidationError("You have already reviewed this movie before!")

        serializer.save(watchlist=movie, user_review=user)

        agg = Review.objects.filter(watchlist=movie).aggregate(  # 2) احسب من الداتابيز
            avg=Avg("rating"), n=Count("rating")
        )
        movie.avg_rating = agg["avg"] or 0
        movie.number_ratings = agg["n"]
        movie.save()





class ReviewList(generics.ListAPIView):
    # queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    # permission_classes = [IsAuthenticated]
    # throttle_classes = [ReviewListThrottle, AnonRateThrottle]
    # filter_backends = [DjangoFilterBackend]
    # filterset_fields = ['user_review__username', 'active']
    filter_backends = [filters.SearchFilter]
    search_fields = ['user_review__username', 'watchlist__title']

    def get_queryset(self):
        pk = self.kwargs["pk"]
        return Review.objects.filter(watchlist=pk)

class ReviewDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated, IsReviewUserOrReadOnly]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "review-detail"

    def perform_update(self, serializer):
        review = serializer.save()
        movie = review.watchlist
        agg = Review.objects.filter(watchlist=movie).aggregate(
            avg=Avg("rating"), n=Count("rating")
        )
        movie.avg_rating = agg["avg"] or 0
        movie.number_ratings = agg["n"]
        movie.save()

    def perform_destroy(self, instance):
        movie = instance.watchlist
        instance.delete()
        agg = Review.objects.filter(watchlist=movie).aggregate(
            avg=Avg("rating"), n=Count("rating")
        )
        movie.avg_rating = agg["avg"] or 0
        movie.number_ratings = agg["n"]
        movie.save()

# class ReviewDetail(mixins.RetrieveModelMixin, generics.GenericAPIView):
#     queryset = Review.objects.all()
#     serializer_class = ReviewSerializer

#     def get(self, request, *args, **kwargs):
#         return self.retrieve(request, *args, **kwargs)

# class ReviewList(mixins.ListModelMixin, mixins.CreateModelMixin, generics.GenericAPIView):
#     queryset = Review.objects.all()
#     serializer_class = ReviewSerializer

#     def get(self, request, *args, **kwargs):
#         return self.list(request, *args, **kwargs)

#     def post(self, request, *args, **kwargs):
#         return self.create(request, *args, **kwargs)


class StreamPlatformVS(viewsets.ModelViewSet):
    """
    A viewset for viewing and editing user instances.
    """
    serializer_class = StreamPlatformSerializer
    queryset = StreamPlatform.objects.all()
    permission_classes = [IsAdminOrreadOnly]


# class StreamPlatformAV(APIView):
#     permission_classes = [IsAdminOrreadOnly]

#     def get(self, request):
#         platform = StreamPlatform.objects.all()
#         return Response(StreamPlatformSerializer(platform, many=True).data)

#     def post(self, request):
#         serializer = StreamPlatformSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors)

class WatchListAV(generics.ListCreateAPIView):
    queryset = WatchList.objects.all()
    serializer_class = WatchListSerializer
    permission_classes = [IsAdminOrreadOnly]
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    search_fields = ["title", "storyline"]
    ordering_fields = ["title", "avg_rating", "created"]
    pagination_class = WatchListPagination

class WatchlistGv(generics.ListAPIView):
    queryset = WatchList.objects.all()
    serializer_class = WatchListSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['title', 'avg_rating', 'number_ratings', 'created', "platform"]
    pagination_class = WatchListPagination



class WatchListDetailAV(APIView):
    permission_classes = [IsAdminOrreadOnly]

    def get(self, request, pk):
        movies = get_object_or_404(WatchList, pk=pk)
        return Response(WatchListSerializer(movies).data)

    def put(self, request, pk):
        movies = get_object_or_404(WatchList, pk=pk)
        serializer = WatchListSerializer(movies, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        movies = get_object_or_404(WatchList, pk=pk)
        movies.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
