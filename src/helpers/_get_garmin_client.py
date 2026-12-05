import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from garminconnect import Garmin


@dataclass(frozen=True)
class GarminConfiguration:
    activity_fetch_limit: int


def get_garmin_client() -> tuple[Garmin, GarminConfiguration]:
    load_dotenv()

    print("Initializing Garmin client...")

    garmin_client = _get_garmin_client()
    garmin_configuration = _get_garmin_configuration()

    print("Garmin client authenticated successfully.")

    return garmin_client, garmin_configuration


def _get_garmin_client() -> Garmin:
    garmin_auth_token = os.getenv("GARMIN_AUTH_TOKEN")
    tokenstore = os.getenv("GARMIN_TOKENSTORE_PATH")

    if not tokenstore and not garmin_auth_token:
        raise ValueError(
            "GARMIN_AUTH_TOKEN is required. "
            "See README_AUTH_SETUP.md for instructions on generating a token."
        )

    garmin_client = Garmin()

    if tokenstore:
        token_file = Path(tokenstore) / "garmin_tokens.json"
        if token_file.is_file():
            # Loading from a file lets garminconnect write refreshed tokens back
            # to the token store as they rotate during login or API requests.
            garmin_client.login(tokenstore=tokenstore)
        else:
            if not garmin_auth_token:
                raise ValueError(
                    "GARMIN_AUTH_TOKEN is required to initialize the token store."
                )
            # Seed the persistent store from the repository secret on the first
            # run. The refreshed token is then captured from the client.
            garmin_client.login(tokenstore=garmin_auth_token)
            garmin_client.client.dump(tokenstore)
    else:
        # Keep local runs compatible with the existing inline-token setup.
        garmin_client.login(tokenstore=garmin_auth_token)

    return garmin_client


def _get_garmin_configuration():
    return GarminConfiguration(
        activity_fetch_limit=int(os.getenv("GARMIN_ACTIVITIES_FETCH_LIMIT", "10")),
    )
