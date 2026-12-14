from django.urls import reverse
from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token

from watchlist_app import models
from watchlist_app.api import serializers


class StreamPlatformTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="example", password="example")
        self.token = Token.objects.get(user__username=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)
        self.stream = models.StreamPlatform.objects.create(
                                                            name="Disney+",
                                                            about="Disney streaming service",
                                                            website="https://www.disneyplus.com",
                                                            )

    def test_streamplatform_create(self):
        data = {
            "name": "Disney+",
            "about": "Disney streaming service",
            "website": "https://www.disneyplus.com",
        }
        response = self.client.post(reverse("stream-platform-list"), data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_streamplatform_list(self):
        response = self.client.get(reverse("stream-platform-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_streamplatfrom_list_id(self):
        response = self.client.get(reverse("stream-platform-detail", args=(self.stream.id,)))
        self.assertEqual(response.status_code, status.HTTP_200_OK)



class WatchListTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="example", password="example")
        self.token = Token.objects.get(user__username=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)
        self.stream = models.StreamPlatform.objects.create(
                                                        name="Disney+",
                                                        about="Disney streaming service",
                                                        website="https://www.disneyplus.com",
                                                        )

        self.watchlist = models.WatchList.objects.create(platform=self.stream, title="Example Title", storyline="Example Storyline", active=True)

    def test_watchlist_create(self):
        data = {
            "platform": self.stream.id,
            "title": "Example Movie",
            "storyline": "Example Story",
            "active": True,
        }
        response = self.client.post(reverse("Watch-list"), data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_watchlist_list(self):
        response = self.client.get(reverse("Watch-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_watchlist_id(self):
        response = self.client.get(reverse("Watch-details", args=(self.watchlist.id,)))
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ReviewTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="example", password="example")
        self.token = Token.objects.get(user__username=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)
        self.stream = models.StreamPlatform.objects.create(
                                                        name="Disney+",
                                                        about="Disney streaming service",
                                                        website="https://www.disneyplus.com",
                                                        )

        self.watchlist = models.WatchList.objects.create(platform=self.stream, title="Example Title", storyline="Example Storyline", active=True)

    def test_review_create(self):
        data = {
            "rating" : 5,
            "description": "Greate movie!!!!",
            "active" : True,
        }
        response = self.client.post(reverse("review-create", args=[self.watchlist.id]), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(models.Review.objects.get().rating, 5)

        response = self.client.post(reverse("review-create", args=[self.watchlist.id]), data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_review_create_unauth(self):
        self.client.credentials()
        data = {
            "rating": 5,
            "description": "Great Movie!",
            "active": True,
        }
        response = self.client.post(
            reverse("review-create", args=(self.watchlist.id,)), data
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_review(self):
        response = self.client.get(f"/watch/reviews/?username={self.user.username}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)