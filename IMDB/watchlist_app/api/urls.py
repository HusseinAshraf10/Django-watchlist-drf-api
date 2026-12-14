from django.urls import path, include
from watchlist_app.api import views
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("streams", views.StreamPlatformVS, basename="stream-platform")


urlpatterns = [
    path("list/", views.WatchListAV.as_view(), name="Watch-list" ),
    path("list2/", views.WatchlistGv.as_view(), name="Watch-list2" ),
    path("list/<int:pk>/", views.WatchListDetailAV.as_view(), name= "Watch-details"),
    path("", include(router.urls)),
    path("<int:pk>/review-create/", views.ReviewCreate.as_view(), name="review-create"),
    path("<int:pk>/reviews/", views.ReviewList.as_view(), name="review-list"),
    path("review/<int:pk>/", views.ReviewDetail.as_view(), name="review-detail"),
    path("reviews/", views.UserReview.as_view(), name="user-review"),
]
