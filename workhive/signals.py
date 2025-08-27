# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile, Exchange, Transaction, Balance
import logging

logger = logging.getLogger(__name__)
# 1. Auto-create profile when a new user registers
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    user_profile, profile_created = UserProfile.objects.get_or_create(user=instance)
    balance, balance_created = Balance.objects.get_or_create(user=user_profile)
    if balance_created:
        balance.amount = 100  # Initial credits
        balance.save()
    user_profile.balance = balance
    user_profile.save()
    if not profile_created:
        logger.info(f"UserProfile already exists for user {instance.username}")
    if not balance_created:
        logger.info(f"Balance already exists for user {instance.username}")

# 2. Save profile whenever User is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    try:
        instance.userprofile.save()
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=instance)


# 3. Handle credits on completed exchange
@receiver(post_save, sender=Exchange)
def update_credits_on_completion(sender, instance, **kwargs):
    if instance.status == "COMPLETED":
        credit_value = instance.skill.credit_value
        provider = instance.provider
        requester = instance.requester

        # Update balances safely
        provider_balance, _ = Balance.objects.get_or_create(user=provider)
        requester_balance, _ = Balance.objects.get_or_create(user=requester)

        provider_balance.amount += credit_value
        requester_balance.amount -= credit_value
        if requester_balance.amount >= credit_value:
            requester_balance.amount -= credit_value
        else:
            requester_balance.amount = 0  # Prevent negative balance

        provider_balance.save() 
        requester_balance.save()

        # Log transactions
        Transaction.objects.create(
            user=provider,
            exchange=instance,
            amount=credit_value,
            description=f"Earned {credit_value} credits for providing {instance}"
        )
        Transaction.objects.create(
            user=requester,
            exchange=instance,
            amount=credit_value,
            description=f"Spent {credit_value} credits for requesting {instance}"
        )
   

        # Add credits to provider
        provider_profile = instance.provider
        provider_profile.credits += credit_value
        provider_profile.save()

        # Deduct credits from requester (if they have enough)
        requester_profile = instance.requester
        if requester_profile.credits >= credit_value:
            requester_profile.credits -= credit_value
        else:
            # Prevent negative balance (could raise error instead)
            requester_profile.credits = 0
        requester_profile.save()

@receiver(post_save, sender=User)
def create_user_balance(sender, instance, created, **kwargs):
    if created:
        try:
            user_profile = instance.userprofile
        except UserProfile.DoesNotExist:
            user_profile = UserProfile.objects.create(user=instance)
            balance, balance_created = Balance.objects.get_or_create(user=user_profile)
            if balance_created:
                balance.amount = 100  # Initial credits
                balance.save()
            user_profile.balance = balance
            user_profile.save()
    try:
        instance.userprofile.balance.save()
    except (UserProfile.DoesNotExist, Balance.DoesNotExist):
        user_profile, _ = UserProfile.objects.get_or_create(user=instance)
        balance = Balance.objects.create(user=user_profile)
        user_profile.balance = balance
        user_profile.save()
    try:
        balance = instance.userprofile.balance
    except Balance.DoesNotExist:
        balance = Balance.objects.create(user=instance.userprofile)
    instance.userprofile.balance = balance
    instance.userprofile.save()
@receiver(post_save, sender=Exchange)
def update_balance_on_completion(sender, instance, **kwargs):
    if instance.status == "COMPLETED":
        credit_value = instance.skill.credit_value
        provider_balance = instance.provider.user.balance
        requester_balance = instance.requester.user.balance

        # Update balances
        provider_balance.credit(credit_value)
        requester_balance.credit(credit_value)

        # record transactions
        Transaction.objects.create(
            user=instance.provider,
            exchange=instance,
            amount=credit_value,
            description=f"Earned {credit_value} credits for {instance.skill.name}"
        )
        Transaction.objects.create(
            user=instance.requester,
            exchange=instance,
            amount=-credit_value,
            description=f"Spent {credit_value} credits on {instance.skill.name}"
        )

