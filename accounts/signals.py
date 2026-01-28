from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from allauth.socialaccount.signals import pre_social_login
from allauth.socialaccount.models import SocialAccount
from .models import Profile
import requests
from django.core.files.base import ContentFile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Create a profile for new users"""
    if created:
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the profile when user is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()


@receiver(pre_social_login)
def populate_profile_from_social(sender, request, sociallogin, **kwargs):
    """
    Populate user profile from social login data (Google OAuth)
    Downloads and saves the profile picture locally
    """
    if sociallogin.account.provider == 'google':
        user = sociallogin.user

        # Get or create profile
        if user.id:
            profile, created = Profile.objects.get_or_create(user=user)
        else:
            # User doesn't exist yet, will be created after signup
            return

        # Get extra data from Google
        extra_data = sociallogin.account.extra_data

        # Get profile picture URL
        picture_url = extra_data.get('picture')

        if picture_url:
            try:
                # Download the image from Google
                response = requests.get(picture_url, timeout=10)
                if response.status_code == 200:
                    # Save the image to the profile
                    file_name = f"{user.username}_google_profile.jpg"
                    profile.profile_picture.save(
                        file_name,
                        ContentFile(response.content),
                        save=True
                    )
            except Exception as e:
                # If download fails, just continue without the image
                print(f"Failed to download Google profile picture: {e}")
                pass