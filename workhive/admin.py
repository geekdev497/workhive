from django.contrib import admin
from .models import UserProfile, Skill, UserSkill, Exchange, Balance, Review


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'credit_value')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'credits')

@admin.register(Balance)
class BalanceAdmin(admin.ModelAdmin):
    list_display = ("user", "amount")

admin.site.register(UserSkill)
admin.site.register(Exchange)
admin.site.register(Review)

# Register your models here.
