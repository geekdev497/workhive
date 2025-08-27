from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Q
from .models import UserProfile, Transaction, Skill, Exchange


# -------------------------
# AUTH VIEWS
# -------------------------

def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "workhive/signup.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard")
    else:
        form = AuthenticationForm()
    return render(request, "workhive/login.html", {"form": form})


# -------------------------
# DASHBOARD + FEATURES
# -------------------------

@login_required
def dashboard_view(request):
    profile = get_object_or_404(UserProfile, user=request.user)

    balance = getattr(profile, "balance", None)  # safer lookup
    transactions = Transaction.objects.filter(user=profile).order_by("-timestamp")[:10]
    skills = profile.skills.all()  # many-to-many
    exchanges = Exchange.objects.filter(
        requester=profile
    ).order_by("-created_at")[:5]  # recent exchanges

    return render(request, "workhive/dashboard.html", {
        "balance": balance,
        "transactions": transactions,
        "skills": skills,
        "exchanges": exchanges,
    })


@login_required
def transaction_history(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    transactions = Transaction.objects.filter(user=profile).order_by("-timestamp")

    return render(request, "workhive/transaction_history.html", {
        "transactions": transactions
    })


@login_required
def balance_view(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    balance = getattr(profile, "balance", None)

    return render(request, "workhive/balance.html", {"balance": balance})

@login_required 
def add_skill_view(request):
    profile = get_object_or_404(UserProfile, user=request.user)
    if request.method == "POST":
        skill_id = request.POST.getlist("skills")
        credit_value = request.POST.get("credit_value")
        if skill_id and credit_value:
            skill = Skill.objects.get(id=skill_id)
            profile.skills.add(skill)
            profile.save()
            return redirect("dashboard")
    skills = Skill.objects.exclude(id__in=profile.skills.values_list("id", flat=True))
    return render(request, "workhive/add_skill.html", {"skills": skills})