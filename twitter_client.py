import os

import tweepy


def get_client() -> tweepy.Client:
    return tweepy.Client(
        consumer_key=os.environ["TWITTER_API_KEY"],
        consumer_secret=os.environ["TWITTER_API_SECRET"],
        access_token=os.environ["TWITTER_ACCESS_TOKEN"],
        access_token_secret=os.environ["TWITTER_ACCESS_SECRET"],
    )


def post_tweet(text: str) -> str:
    """Posts a tweet and returns its ID as a string."""
    client = get_client()
    response = client.create_tweet(text=text)
    return str(response.data["id"])
