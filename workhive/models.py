# models.py
from django.db import models
from django.contrib.auth.models import User


class Skill(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=100, blank=True)
    credit_value = models.IntegerField(default=10)  # dynamic value per skill

    def __str__(self):
        return f"{self.name} ({self.credit_value} credits)"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)
    credits = models.IntegerField(default=0)
    skills = models.ManyToManyField(Skill, through="UserSkill", related_name="profiles")

    def __str__(self):
        return self.user.username


class UserSkill(models.Model):
    SKILL_TYPE_CHOICES = [
        ('OFFERED', 'Offered'),
        ('NEEDED', 'Needed'),
    ]
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    skill_type = models.CharField(max_length=10, choices=SKILL_TYPE_CHOICES)
    level = models.CharField(max_length=50, default="beginner")
    def __str__(self):
        return f"{self.user.user.username} - {self.skill.name} ({self.skill_type})"


class Exchange(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('COMPLETED', 'Completed'),
        ('DECLINED', 'Declined'),
    ]
    requester = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='requests_made')
    provider = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='requests_received')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.requester} ↔ {self.provider} ({self.status})"

class Transaction(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name="transactions")
    exchange = models.ForeignKey(Exchange, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.IntegerField()  # positive (credit) / negative (debit)
    description = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.user.username}: {self.amount} ({self.description})"

class Balance(models.Model):
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name="balance")
    amount = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.user.username} - {self.amount} credits"

    def credit(self, value):
        """Increase balance"""
        self.amount += value
        self.save()

    def debit(self, value):
        """Decrease balance"""
        if self.amount >= value:
            self.amount -= value
            self.save()
            return True
        return False # Insufficient balance


class Review(models.Model):
    exchange = models.OneToOneField(Exchange, on_delete=models.CASCADE)
    rating = models.IntegerField(default=0)  # 1–5 stars
    comment = models.TextField(blank=True)

    def __str__(self):
        return f"Review for {self.exchange} - {self.rating}⭐"

